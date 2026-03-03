from somecloud.core import conf, msg

from ..client import NetboxAPI
from ..types.extras import CustomField

from .utils import get_custom_field_name

CUSTOM_FIELD_OBJECT_TYPES = [
    'ipam.iprange',
    'ipam.ipaddress',
    'ipam.prefix',
    'virtualization.cluster',
    'virtualization.virtualmachine',
    'virtualization.vminterface',
    'virtualization.virtualdisk'
]


def build_custom_field_object(ipam_name: str) -> CustomField:
    config = conf.netbox[ipam_name]
    name = get_custom_field_name(config.instance_id)
    instance_suffix = f" ({config.instance_id})" if config.instance_id else ""


    return CustomField(
        object_types=CUSTOM_FIELD_OBJECT_TYPES,
        type=CustomField.Type.text,
        name=name,
        label=f"Somecloud ext-ID{instance_suffix}",
        description="Used to tag objects managed by Somecloud",
        ui_editable=CustomField.UIEditable.no,
        validation_regex=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
    )


def check_if_custom_field_exists(client: NetboxAPI) -> bool:
    name = get_custom_field_name(client._instance_id)
    field = client.get_custom_field_by_name(name)
    if field:
        msg.success("Custom field exists in Netbox")
        return True
    else:
        msg.info("Custom field does not exist in Netbox")
        return False

def create_custom_field(client):
    field = build_custom_field_object(client._instance_id)
    cf = client.create_custom_field(field)
    msg.change(f"Created new CustomField, ID: {cf.id}, name: {cf.name}")


def setup_netbox(instance_name: str, client: NetboxAPI, commit: bool = False):
    msg.info("# # # Checking Netbox config...")
    msg.info("Checking custom field...")
    field_exists = check_if_custom_field_exists(client)
    if not field_exists:
        if commit:
            create_custom_field(client)
        else:
            msg.warning("Not creating custom field as commit is false")
    msg.success("Netbox setup done!")
