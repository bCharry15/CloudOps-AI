from enum import StrEnum


class Permission(StrEnum):
    INCIDENTS_READ = "incidents:read"
    INCIDENTS_WRITE = "incidents:write"
    SECURITY_ANALYZE = "security:analyze"
    MEMBERS_READ = "members:read"
    MEMBERS_MANAGE = "members:manage"
    ORGANIZATION_MANAGE = "organization:manage"


ROLE_PERMISSIONS: dict[str, frozenset[Permission]] = {
    "organization_admin": frozenset(
        {
            Permission.INCIDENTS_READ,
            Permission.INCIDENTS_WRITE,
            Permission.SECURITY_ANALYZE,
            Permission.MEMBERS_READ,
            Permission.MEMBERS_MANAGE,
            Permission.ORGANIZATION_MANAGE,
        }
    ),
    "devops_engineer": frozenset(
        {
            Permission.INCIDENTS_READ,
            Permission.INCIDENTS_WRITE,
        }
    ),
    "security_analyst": frozenset(
        {
            Permission.INCIDENTS_READ,
            Permission.SECURITY_ANALYZE,
        }
    ),
    "viewer": frozenset(
        {
            Permission.INCIDENTS_READ,
        }
    ),
}


def get_permissions(
    role_code: str,
) -> frozenset[Permission]:
    return ROLE_PERMISSIONS.get(
        role_code,
        frozenset(),
    )