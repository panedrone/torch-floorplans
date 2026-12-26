"""the COCO answer of the viewer in web/ (plan_io.coco()), for the API docs"""
from pydantic import BaseModel


class CocoInfo(BaseModel):
    description: str  # the checkpoint the prediction was made by
    device: str = ""  # where the server runs it: "cpu" or "cuda" (not part of COCO; the viewer shows it as a badge)


class CocoImage(BaseModel):
    id: int
    file_name: str
    width: int
    height: int


class CocoCategory(BaseModel):
    id: int
    name: str


class CocoAnnotation(BaseModel):
    id: int
    image_id: int
    category_id: int
    score: float
    bbox: list[float]  # [x, y, width, height]
    area: float
    segmentation: list[list[float]]  # one polygon, 4 corners or more (docs/adr/0020): [[x1, y1, ... xn, yn]]
    iscrowd: int


class CocoPrediction(BaseModel):
    """the answer of the inference routes of the viewer in web/: plan_io.coco()"""
    info: CocoInfo
    images: list[CocoImage]
    categories: list[CocoCategory]
    annotations: list[CocoAnnotation]
