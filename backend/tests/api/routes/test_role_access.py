import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlmodel import Session, select

from app import crud
from app.api.routes.users import _ensure_another_active_admin
from app.core.config import settings
from app.models import User, UserCreate, UserRole
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string


def create_user_with_role(db: Session, role: UserRole) -> tuple[User, str]:
    password = random_lower_string()
    user = crud.create_user(
        session=db,
        user_create=UserCreate(email=random_email(), password=password, role=role),
    )
    return user, password


def test_manager_reads_users_without_extra_fields(
    client: TestClient, db: Session
) -> None:
    _, _ = create_user_with_role(db, UserRole.MEMBER)
    manager, password = create_user_with_role(db, UserRole.MANAGER)
    headers = user_authentication_headers(
        client=client, email=manager.email, password=password
    )

    response = client.get(f"{settings.API_V1_STR}/users/", headers=headers)

    assert response.status_code == 200
    result = response.json()
    assert result["count"] >= 2
    assert result["data"]
    assert set(result["data"][0]) == {
        "id",
        "full_name",
        "email",
        "role",
        "is_active",
    }


def test_manager_reads_other_profile_without_extra_fields(
    client: TestClient, db: Session
) -> None:
    member, _ = create_user_with_role(db, UserRole.MEMBER)
    manager, password = create_user_with_role(db, UserRole.MANAGER)
    headers = user_authentication_headers(
        client=client, email=manager.email, password=password
    )

    response = client.get(f"{settings.API_V1_STR}/users/{member.id}", headers=headers)

    assert response.status_code == 200
    assert set(response.json()) == {
        "id",
        "full_name",
        "email",
        "role",
        "is_active",
    }


def test_member_cannot_read_other_profile(client: TestClient, db: Session) -> None:
    other_member, _ = create_user_with_role(db, UserRole.MEMBER)
    member, password = create_user_with_role(db, UserRole.MEMBER)
    headers = user_authentication_headers(
        client=client, email=member.email, password=password
    )

    response = client.get(
        f"{settings.API_V1_STR}/users/{other_member.id}", headers=headers
    )

    assert response.status_code == 403
    assert (
        client.get(f"{settings.API_V1_STR}/users/me", headers=headers).status_code
        == 200
    )


def test_manager_cannot_change_other_users(client: TestClient, db: Session) -> None:
    target, _ = create_user_with_role(db, UserRole.MEMBER)
    manager, password = create_user_with_role(db, UserRole.MANAGER)
    headers = user_authentication_headers(
        client=client, email=manager.email, password=password
    )

    response = client.patch(
        f"{settings.API_V1_STR}/users/{target.id}",
        headers=headers,
        json={"role": "admin"},
    )

    assert response.status_code == 403

    db.refresh(target)
    assert target.role == UserRole.MEMBER


def test_manager_cannot_change_other_user_active_status(
    client: TestClient, db: Session
) -> None:
    target, _ = create_user_with_role(db, UserRole.MEMBER)
    manager, password = create_user_with_role(db, UserRole.MANAGER)
    headers = user_authentication_headers(
        client=client, email=manager.email, password=password
    )

    response = client.patch(
        f"{settings.API_V1_STR}/users/{target.id}",
        headers=headers,
        json={"is_active": False},
    )

    assert response.status_code == 403
    db.refresh(target)
    assert target.is_active is True


def test_admin_can_change_user_role_and_existing_access_updates(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
) -> None:
    member, password = create_user_with_role(db, UserRole.MEMBER)
    member_headers = user_authentication_headers(
        client=client, email=member.email, password=password
    )
    metrics_url = f"{settings.API_V1_STR}/metrics/"

    assert client.get(metrics_url, headers=member_headers).status_code == 403

    response = client.patch(
        f"{settings.API_V1_STR}/users/{member.id}",
        headers=superuser_token_headers,
        json={"role": "manager"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "manager"
    assert client.get(metrics_url, headers=member_headers).status_code == 200


def test_admin_can_deactivate_and_reactivate_user_with_existing_session(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
) -> None:
    member, password = create_user_with_role(db, UserRole.MEMBER)
    member_headers = user_authentication_headers(
        client=client, email=member.email, password=password
    )
    profile_url = f"{settings.API_V1_STR}/users/me"

    assert client.get(profile_url, headers=member_headers).status_code == 200

    deactivate = client.patch(
        f"{settings.API_V1_STR}/users/{member.id}",
        headers=superuser_token_headers,
        json={"is_active": False},
    )
    assert deactivate.status_code == 200
    assert deactivate.json()["is_active"] is False
    assert client.get(profile_url, headers=member_headers).status_code == 400

    reactivate = client.patch(
        f"{settings.API_V1_STR}/users/{member.id}",
        headers=superuser_token_headers,
        json={"is_active": True},
    )
    assert reactivate.status_code == 200
    assert reactivate.json()["is_active"] is True
    assert client.get(profile_url, headers=member_headers).status_code == 200


def test_admin_rejects_invalid_role_and_status_updates(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    member, _ = create_user_with_role(db, UserRole.MEMBER)

    for payload in (
        {"role": "unknown"},
        {"role": None},
        {"is_active": None},
    ):
        response = client.patch(
            f"{settings.API_V1_STR}/users/{member.id}",
            headers=superuser_token_headers,
            json=payload,
        )
        assert response.status_code == 422

    db.refresh(member)
    assert member.role == UserRole.MEMBER
    assert member.is_active is True


def test_concurrent_admin_deactivation_keeps_one_active_admin(
    client: TestClient, db: Session
) -> None:
    bootstrap_admin = crud.get_user_by_email(session=db, email=settings.FIRST_SUPERUSER)
    assert bootstrap_admin
    db.exec(update(User).where(User.id == bootstrap_admin.id).values(is_active=False))
    db.commit()

    admin_a, password_a = create_user_with_role(db, UserRole.ADMIN)
    admin_b, password_b = create_user_with_role(db, UserRole.ADMIN)
    headers_a = user_authentication_headers(
        client=client, email=admin_a.email, password=password_a
    )
    headers_b = user_authentication_headers(
        client=client, email=admin_b.email, password=password_b
    )
    barrier = Barrier(2)

    def deactivate(headers: dict[str, str], target_id: uuid.UUID):
        barrier.wait(timeout=10)
        return client.patch(
            f"{settings.API_V1_STR}/users/{target_id}",
            headers=headers,
            json={"is_active": False},
        )

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            response_a = executor.submit(deactivate, headers_a, admin_b.id)
            response_b = executor.submit(deactivate, headers_b, admin_a.id)
            statuses = sorted(
                (
                    response_a.result(timeout=20).status_code,
                    response_b.result(timeout=20).status_code,
                )
            )

        assert statuses in ([200, 400], [200, 409])
        db.expire_all()
        active_admins = db.exec(
            select(User).where(User.role == UserRole.ADMIN, User.is_active.is_(True))
        ).all()
        assert len(active_admins) == 1
    finally:
        db.exec(
            update(User).where(User.id == bootstrap_admin.id).values(is_active=True)
        )
        db.commit()


def test_metrics_are_available_to_manager_but_not_member(
    client: TestClient, db: Session
) -> None:
    manager, manager_password = create_user_with_role(db, UserRole.MANAGER)
    member, member_password = create_user_with_role(db, UserRole.MEMBER)
    manager_headers = user_authentication_headers(
        client=client, email=manager.email, password=manager_password
    )
    member_headers = user_authentication_headers(
        client=client, email=member.email, password=member_password
    )

    assert (
        client.get(
            f"{settings.API_V1_STR}/metrics/", headers=manager_headers
        ).status_code
        == 200
    )
    assert (
        client.get(
            f"{settings.API_V1_STR}/metrics/", headers=member_headers
        ).status_code
        == 403
    )


def test_metrics_returns_the_approved_placeholder(
    client: TestClient,
    superuser_token_headers: dict[str, str],
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/metrics/", headers=superuser_token_headers
    )

    assert response.status_code == 200
    assert response.json() == {
        "available": False,
        "message": "Metrics are not implemented yet.",
    }


def test_metrics_requires_authentication(client: TestClient) -> None:
    response = client.get(f"{settings.API_V1_STR}/metrics/")

    assert response.status_code == 401


def test_existing_token_uses_current_role_after_role_change(
    client: TestClient, db: Session
) -> None:
    manager, password = create_user_with_role(db, UserRole.MANAGER)
    headers = user_authentication_headers(
        client=client, email=manager.email, password=password
    )
    metrics_url = f"{settings.API_V1_STR}/metrics/"

    assert client.get(metrics_url, headers=headers).status_code == 200

    db.exec(update(User).where(User.id == manager.id).values(role=UserRole.MEMBER))
    db.commit()

    assert client.get(metrics_url, headers=headers).status_code == 403


def test_existing_token_respects_deactivation_and_reactivation(
    client: TestClient, db: Session
) -> None:
    member, password = create_user_with_role(db, UserRole.MEMBER)
    headers = user_authentication_headers(
        client=client, email=member.email, password=password
    )
    me_url = f"{settings.API_V1_STR}/users/me"

    assert client.get(me_url, headers=headers).status_code == 200

    db.exec(update(User).where(User.id == member.id).values(is_active=False))
    db.commit()
    assert client.get(me_url, headers=headers).status_code == 400

    db.exec(update(User).where(User.id == member.id).values(is_active=True))
    db.commit()
    assert client.get(me_url, headers=headers).status_code == 200


def test_admin_cannot_change_own_role_or_deactivate_self(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    admin = crud.get_user_by_email(session=db, email=settings.FIRST_SUPERUSER)
    assert admin

    response = client.patch(
        f"{settings.API_V1_STR}/users/{admin.id}",
        headers=superuser_token_headers,
        json={"role": "manager"},
    )

    assert response.status_code == 403

    response = client.patch(
        f"{settings.API_V1_STR}/users/{admin.id}",
        headers=superuser_token_headers,
        json={"is_active": False},
    )

    assert response.status_code == 403
    db.refresh(admin)
    assert admin.role == UserRole.ADMIN
    assert admin.is_active is True


def test_admin_guard_rejects_removing_last_active_admin(db: Session) -> None:
    admin = crud.get_user_by_email(session=db, email=settings.FIRST_SUPERUSER)
    assert admin

    savepoint = db.begin_nested()
    db.exec(
        update(User)
        .where(User.role == UserRole.ADMIN, User.id != admin.id)
        .values(is_active=False)
    )
    with pytest.raises(HTTPException) as exc_info:
        _ensure_another_active_admin(db, admin)
    assert exc_info.value.status_code == 409
    savepoint.rollback()
