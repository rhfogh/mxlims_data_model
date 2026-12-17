

    sample_id: UUID | None = Field(
        None,
        alias="sampleId",
        description="uuid for constituent sample",
        title="SampleId",
    )
    container_id: UUID | None = Field(
        None,
        alias="containerId",
        description="uuid for LogisticalSample container",
        title="containerId",
    )