from apps.platform.core.exceptions import NotFoundError

from .tng import TngGateway

_GATEWAYS = {TngGateway.name: TngGateway}


def get_gateway(name: str):
    try:
        return _GATEWAYS[name]()
    except KeyError as exc:
        raise NotFoundError(f"Unknown gateway: {name}") from exc
