

    sample_id: UUID | None = Field(
        None, alias="sampleId", description="uuid for related sample", title="SampleId"
    )
    started_from_id: UUID | None = Field(
        None,
        alias="startedFromId",
        description="uuid for JOPb from which this Job was started",
        title="StartedFromId",
    )
    logistical_sample_id: UUID | None = Field(
        None,
        alias="logisticalSampleId",
        description="uuid for LogisticalSample related to Job",
        title="LogisticalSampleId",
    )
    reference_data_ids: list[UUID] | None = Field(
        default_factory=list,
        alias="referenceDataIds",
        description="uuid for reference Datasets",
        title="ReferenceDataId",
    )
    template_data_ids: list[UUID] | None = Field(
        default_factory=list,
        alias="templateDataIds",
        description="uuid for template Datasets",
        title="TemplateDataId",
    )
    input_data_ids: list[UUID] | None = Field(
        default_factory=list,
        alias="inputDataIds",
        description="uuid for input Datasets",
        title="InputDataId",
    )