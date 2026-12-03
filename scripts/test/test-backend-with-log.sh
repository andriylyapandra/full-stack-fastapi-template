#!/usr/bin/env bash

set -Eeuo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd -- "$script_dir/../.." && pwd)"
log_dir="$repo_root/test-results"
run_timestamp="$(date +%Y-%m-%d_%H-%M-%S)"
log_file="$log_dir/backend-tests-$run_timestamp.log"
db_container="backend-test-db-${run_timestamp//[-_:]/}-${RANDOM}"
db_password="test-only-${RANDOM}-${RANDOM}"

mkdir -p "$log_dir"
exec > >(tee "$log_file") 2>&1

cleanup() {
  if docker container inspect "$db_container" >/dev/null 2>&1; then
    docker stop "$db_container" >/dev/null
  fi
}
trap cleanup EXIT

echo "Test output: $log_file"
echo "Starting an isolated PostgreSQL container for this test run..."
docker run --detach --rm \
  --name "$db_container" \
  --env POSTGRES_PASSWORD="$db_password" \
  --env POSTGRES_DB=app_test \
  --publish 127.0.0.1::5432 \
  postgres:18

port_binding="$(docker port "$db_container" 5432/tcp | head -n 1)"
db_port="${port_binding##*:}"
if [[ -z "$db_port" || "$db_port" == "$port_binding" ]]; then
  echo "Could not determine the temporary PostgreSQL port." >&2
  exit 1
fi

ready=false
for attempt in {1..40}; do
  if docker exec "$db_container" pg_isready -U postgres -d app_test >/dev/null 2>&1; then
    ready=true
    break
  fi
  sleep 1
done
if [[ "$ready" != true ]]; then
  echo "The temporary PostgreSQL database did not become ready." >&2
  docker logs "$db_container"
  exit 1
fi

export FASTAPI_ENV=development
export DATABASE_URL="postgresql+psycopg://postgres:${db_password}@127.0.0.1:${db_port}/app_test"

cd "$repo_root/backend"

echo "Applying migrations to the disposable test database..."
PYTHONUTF8=1 uv run alembic upgrade head

echo "Running the backend test suite..."
PYTHONUTF8=1 uv run bash scripts/test.sh
