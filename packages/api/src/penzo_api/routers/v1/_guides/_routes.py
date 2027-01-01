"""The user guide, merged from the app and the licensed add-ons."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute

router = APIRouter(route_class=_CoreRoute, tags=["guides"])


class _GuidePartOut(BaseModel):
    source: str
    body: str


class _GuideTopicOut(BaseModel):
    id: str
    title: str
    section: str
    parts: list[_GuidePartOut]


class _Guide(BaseModel):
    items: list[_GuideTopicOut]


@router.get("/guides", summary="List the topics of the user guide")
def list_guides(client: _ClientDep, signed_in: _SignedInDep) -> _Guide:
    return _Guide(
        items=[
            _GuideTopicOut(
                id=topic.id,
                title=topic.title,
                section=topic.section,
                parts=[_GuidePartOut(source=p.source, body=p.body) for p in topic.parts],
            )
            for topic in client.guide_topics()
        ]
    )


# A browser cannot send a header with an image it loads, so this asks for no sign-in: it
# serves only the WebP pictures of the guides shown on this computer.
@router.get("/guides/{source}/images/{name}", summary="Get a picture of the user guide")
def get_guide_image(
    source: Annotated[str, Path(max_length=40)],
    name: Annotated[str, Path(max_length=80)],
    client: _ClientDep,
) -> FileResponse:
    file = client.guide_image(source, name)
    if file is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="no such guide picture")
    return FileResponse(file, media_type="image/webp")
