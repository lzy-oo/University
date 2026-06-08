"""AI 小助手：内置系统指引 + 可选 OpenAI 兼容大模型。"""
import os
import re
from typing import Any

import requests
from django.conf import settings
from django.utils import timezone

from .models import SysUser, SysRole, SysDepartment, SysDictType, SysLog


def _normalize_api_base(base: str) -> str:
    base = (base or '').rstrip('/')
    # DeepSeek 等兼容接口需 /v1 前缀
    if base in ('https://api.deepseek.com', 'http://api.deepseek.com'):
        base = base + '/v1'
    return base


def get_ai_config() -> dict:
    api_key = getattr(settings, 'AI_API_KEY', '') or os.getenv('AI_API_KEY', '')
    api_base = _normalize_api_base(
        getattr(settings, 'AI_API_BASE', '') or os.getenv('AI_API_BASE', '')
    )
    model = getattr(settings, 'AI_MODEL', '') or os.getenv('AI_MODEL', 'gpt-4o-mini')
    enabled = bool(api_key and api_base)
    return {
        'enabled': enabled,
        'model': model if enabled else '',
        'mode': 'llm' if enabled else 'local',
        'tips': '已接入大模型' if enabled else '当前为内置指引模式，配置 AI_API_KEY 与 AI_API_BASE 可启用大模型',
    }


def _system_stats_text() -> str:
    return (
        f'用户 {SysUser.objects.count()} 人（启用 {SysUser.objects.filter(status=1).count()}），'
        f'角色 {SysRole.objects.filter(status=1).count()} 个，'
        f'部门 {SysDepartment.objects.count()} 个，'
        f'字典类型 {SysDictType.objects.count()} 个，'
        f'今日操作日志 {SysLog.objects.filter(create_time__date__gte=timezone.localdate()).count()} 条。'
    )


LOCAL_KNOWLEDGE = """
你是「组织架构管理系统」内置 AI 助手，帮助管理员使用本系统。
主要模块：仪表盘、用户管理、角色管理、菜单/权限、部门管理、操作日志、系统配置、字典管理。
登录：使用管理员分配的账号；初始密码以系统配置或导入规则为准，首次登录须修改密码。
部门为树形结构，建议普通员工挂在末级部门；字典管理在 系统管理 → 字典管理。
同步演示数据：python manage.py sync_demo_data
"""


def _local_reply(message: str, username: str) -> str:
    text = (message or '').strip()
    lower = text.lower()

    if re.search(r'你好|您好|hello|hi\b', lower):
        return f'你好，{username or "管理员"}！我是系统 AI 小助手，可以解答本系统使用问题，或查询简要统计。'

    if re.search(r'统计|概况|数据|多少', text):
        return f'当前系统概况：{_system_stats_text()}'

    if re.search(r'用户|账号', text):
        return (
            '**用户管理**：路径 系统管理 → 用户管理。支持搜索、按部门/角色筛选、新增编辑、'
            '演示数据可通过管理命令 sync_demo_data 同步；账号密码由管理员在用户管理中维护。'
        )

    if re.search(r'角色|权限', text):
        return (
            '**角色管理**：分配菜单、权限与用户；超级管理员角色不可删除。'
            '**权限管理**：维护 permission_code，与角色关联后控制按钮与接口访问。'
        )

    if re.search(r'部门|组织', text):
        return (
            '**部门管理**：树形维护组织架构，可查看部门成员。'
            '员工建议挂在末级部门（如前端组），父级部门人数仅统计直属成员。'
        )

    if re.search(r'字典', text):
        return '**字典管理**：维护字典类型与字典数据，供下拉选项统一引用；接口 GET /api/dict-data/by-type?type=编码。'

    if re.search(r'配置|参数', text):
        return '**系统配置**：键值对形式管理系统名称、默认密码、会话超时等全局参数。'

    if re.search(r'日志', text):
        return '**操作日志**：记录 POST/PUT/DELETE 等写操作，可按用户、模块筛选。'

    if re.search(r'菜单|路由|404', text):
        return (
            '**菜单管理**：配置侧栏与动态路由 component 路径（如 system/dict/DictManage）。'
            '新增菜单后请刷新页面或重新登录以加载路由。'
        )

    if re.search(r'密码|登录', text):
        return '请使用管理员分配的账号登录；忘记密码请联系管理员在用户管理中重置，重置后须首次登录修改密码。'

    return (
        '我可以帮你了解：用户/角色/部门/字典/配置/日志等模块用法，或回复「统计」查看系统概况。\n'
        '若已配置大模型 API，也可进行更自由的问答。'
    )


def _call_llm(messages: list[dict], username: str) -> str:
    api_base = _normalize_api_base(
        getattr(settings, 'AI_API_BASE', '') or os.getenv('AI_API_BASE', '')
    )
    api_key = getattr(settings, 'AI_API_KEY', '') or os.getenv('AI_API_KEY', '')
    model = getattr(settings, 'AI_MODEL', '') or os.getenv('AI_MODEL', 'gpt-4o-mini')
    url = f'{api_base}/chat/completions'

    system_msg = {
        'role': 'system',
        'content': LOCAL_KNOWLEDGE + f'\n当前登录用户：{username}。' + _system_stats_text(),
    }
    payload = {
        'model': model,
        'messages': [system_msg] + messages[-12:],
        'temperature': 0.6,
        'max_tokens': 1024,
    }
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data['choices'][0]['message']['content'].strip()


def chat(messages: list[dict], username: str = '') -> dict[str, Any]:
    """messages: [{role, content}, ...]，最后一条为用户消息。"""
    cfg = get_ai_config()
    last_user = ''
    for m in reversed(messages):
        if m.get('role') == 'user':
            last_user = m.get('content', '')
            break

    if cfg['enabled']:
        try:
            reply = _call_llm(messages, username)
            return {'reply': reply, 'mode': 'llm', 'model': cfg['model']}
        except Exception as e:
            fallback = _local_reply(last_user, username)
            return {
                'reply': f'大模型调用失败（{e}），以下为内置指引：\n\n{fallback}',
                'mode': 'local',
                'error': str(e),
            }

    reply = _local_reply(last_user, username)
    return {'reply': reply, 'mode': 'local'}
