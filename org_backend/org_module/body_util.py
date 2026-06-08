"""解析请求体字段（兼容前端 axios 转 snake_case 与 camelCase）。"""


def get_body_field(data, *keys, default=None):
    if not isinstance(data, dict):
        return default
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
    return default


def get_body_id_list(data, *keys) -> list:
    val = get_body_field(data, *keys, default=[])
    if val is None:
        return []
    if isinstance(val, list):
        return val
    return [val]
