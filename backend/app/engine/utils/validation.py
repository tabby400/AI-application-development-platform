from app.engine.models.build_spec import BuildSpec

def validate_build_spec(spec: dict) -> BuildSpec:
    return BuildSpec.model_validate(spec)