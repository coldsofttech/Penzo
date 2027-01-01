"""The screens of the licensed add-ons."""

from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Path, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute

router = APIRouter(route_class=_CoreRoute, tags=["addons"])

_MEDIA_TYPES = {".js": "text/javascript", ".css": "text/css"}


class _AddonScreen(BaseModel):
    name: str
    script: str
    style: str
    slots: list[str]


class _AddonScreens(BaseModel):
    items: list[_AddonScreen]


@router.get("/addons/ui", summary="List the screens of the licensed add-ons")
def list_addon_ui(client: _ClientDep, signed_in: _SignedInDep) -> _AddonScreens:
    return _AddonScreens(
        items=[
            _AddonScreen(name=ui.name, script=ui.script, style=ui.style, slots=list(ui.slots))
            for ui in client.addon_ui()
        ]
    )


class _AddonActions(BaseModel):
    items: list[str]


@router.get("/addons/actions", summary="List the Pro actions that can be run")
def list_addon_actions(client: _ClientDep, signed_in: _SignedInDep) -> _AddonActions:
    return _AddonActions(items=client.addon_actions())


@router.post("/addons/actions/{name}", summary="Run a Pro action of a licensed add-on")
def run_addon_action(
    name: Annotated[str, Path(max_length=60)],
    arguments: dict[str, Any],
    client: _ClientDep,
    signed_in: _SignedInDep,
) -> dict[str, Any]:
    """Pro. The add-on checks the arguments and what the profile is allowed to do."""
    return client.run_addon_action(name, signed_in.session, arguments)


# A browser cannot send a header with a script it imports, so this asks for no sign-in: it
# serves only the scripts and stylesheets of add-ons licensed on this computer.
@router.get("/addons/{name}/files/{path:path}", summary="Get a file of an add-on's screen")
def get_addon_file(
    name: Annotated[str, Path(max_length=40)],
    path: Annotated[str, Path(max_length=200)],
    client: _ClientDep,
) -> FileResponse:
    file = client.addon_ui_file(name, path)
    if file is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="no such add-on file")
    return FileResponse(file, media_type=_MEDIA_TYPES[file.suffix])
