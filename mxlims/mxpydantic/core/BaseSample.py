

    medium_id: UUID | None = Field(
        None,
        alias="mediumId",
        description="uuid for medium making up Sample",
        title="mediumId",
    )
    parent_sample_id: UUID | None = Field(
        None,
        alias="parentSampleId",
        description="uuid for parent sample, used e.g. for macromolecule sample to which various ligands are added",
        title="parentSampleId",
    )