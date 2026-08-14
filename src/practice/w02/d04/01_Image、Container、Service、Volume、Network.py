from dataclasses import dataclass


@dataclass(frozen=True)
class DeploymentObjects:
    image: str
    services: tuple[str, ...]
    volumes: tuple[str, ...]



def deployment_summary(value: DeploymentObjects) -> str:
    return (
        f"image={value.image}; "
        f"services={','.join(value.services)}; "
        f"volumes={','.join(value.volumes)}"
    )



def data_survives(
    *, container_removed: bool, volume_removed: bool
) -> bool:
    # `*, container_removed, volume_removed`：**keyword-only**（D01 单元 6 讲过）。
    
    return not volume_removed


