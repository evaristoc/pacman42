from pydantic import Field, BaseModel, model_validator, field_validator


class ValidBoardConfig(BaseModel):
    cheat: bool = Field(default=False)
    hub_panels_prop: int = Field(default=5, gt=0, le=5)
    size: int = Field(default=500, ge=500, le=750)
    nb_cells: int = Field(default=10, ge=5, le=15)
    lives: int = Field(default=3, ge=0, le=10)
    bg_color: int = Field(default=0x000000, ge=0x000000, le=0xFFFFFF)
    walls_color: int = Field(default=0x0101F2, ge=0x000000, le=0xFFFFFF)
    pellet_color: int = Field(default=0xFFFFFF, ge=0x000000, le=0xFFFFFF)

    # @field_validator('pellet_color', mode="after")
    # def convert_pellet_color(self, v: str) -> int:
    #     return int(v, 16)


class ValidAppEntriesConfig(BaseModel):
    board: ValidBoardConfig

    @model_validator(mode='before')
    @classmethod
    def assemble_sub_configs(cls, data: dict) -> dict:
        if "board" not in data:
            data["board"] = {
                "cheat": data.get("cheat"),
                "size": data.get("size"),
                "hub_panels_prop": data.get("hub_panels_prop"),
                "pellet_color": data.get("pellet_color"),
                "bg_color": data.get("bg_color"),
                "walls_color": data.get("walls_color")
            }
        data["board"]["walls_color"] = int(data["board"]["walls_color"], 16)
        data["board"]["pellet_color"] = int(data["board"]["pellet_color"], 16)
        data["board"]["bg_color"] = int(data["board"]["bg_color"], 16)
        return data
