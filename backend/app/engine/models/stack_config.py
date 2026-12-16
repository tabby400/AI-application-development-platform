from pydantic import BaseModel


class StackConfig(BaseModel):
    frontend: str
    backend: str
    database: str
    auth: str
    deploy: str