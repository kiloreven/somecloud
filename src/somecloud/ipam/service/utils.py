def get_custom_field_name(instance_id: str | None) -> str:
    """
    This will be used for lookup so it needs to be canonical
    """
    if instance_id is not None:
        return f"somecloud_managed_{instance_id}"
    return "somecloud_managed"


