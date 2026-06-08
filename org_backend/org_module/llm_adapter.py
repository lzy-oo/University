"""NL2SQL LLM 调用适配（OpenAI 兼容 / Ollama）。"""
import json
import re

import requests

from .models import Nl2sqlModel
from .nl2sql_crypto import decrypt_secret
from .sql_guard import extract_sql_from_llm


def _normalize_base(base: str, provider: str) -> str:
    base = (base or '').rstrip('/')
    if provider == Nl2sqlModel.PROVIDER_REMOTE and base and not base.endswith('/v1'):
        if 'compatible-mode' in base or 'openai' in base or 'deepseek' in base:
            if not base.endswith('/v1'):
                base = base + '/v1'
    return base


def chat_for_sql(model: Nl2sqlModel, system_prompt: str, user_question: str, *, temperature: float | None = None) -> str:
    """返回 LLM 原始文本。"""
    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_question},
    ]
    if model.provider == Nl2sqlModel.PROVIDER_OLLAMA:
        return _ollama_chat(model, messages, temperature=temperature)
    return _openai_chat(model, messages, temperature=temperature)


def _openai_chat(model: Nl2sqlModel, messages: list, *, temperature: float | None = None) -> str:
    api_key = decrypt_secret(model.api_key_enc)
    if not api_key:
        raise ValueError('远程模型未配置 API Key，请在「模型配置」中编辑该模型并填写 Key 后保存')
    base = _normalize_base(model.api_base, model.provider)
    if not base:
        raise ValueError('远程模型未配置 API 地址')
    url = f'{base}/chat/completions'
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    payload = {
        'model': model.model_name,
        'messages': messages,
        'temperature': model.temperature if temperature is None else temperature,
        'max_tokens': model.max_tokens,
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 401:
            raise ValueError(
                'API Key 无效或未正确保存，请在「模型配置」中重新填写 DeepSeek API Key，'
                '保存后点击「测试」确认连接成功'
            ) from e
        raise
    data = resp.json()
    return data['choices'][0]['message']['content']


def _ollama_chat(model: Nl2sqlModel, messages: list, *, temperature: float | None = None) -> str:
    base = (model.api_base or 'http://localhost:11434').rstrip('/')
    url = f'{base}/api/chat'
    temp = model.temperature if temperature is None else temperature
    payload = {
        'model': model.model_name,
        'messages': messages,
        'stream': False,
        'options': {'temperature': temp},
    }
    resp = requests.post(url, json=payload, timeout=180)
    resp.raise_for_status()
    return resp.json().get('message', {}).get('content', '')


def test_model_connection(model: Nl2sqlModel) -> tuple[bool, str]:
    try:
        reply = chat_for_sql(
            model,
            '你是助手。仅回复：连接成功',
            'ping',
        )
        if reply and len(reply) < 500:
            return True, '连接成功'
        return True, '连接成功（模型已响应）'
    except Exception as e:
        return False, str(e)[:200]


def generate_sql(model: Nl2sqlModel, schema_text: str, question: str, max_rows: int) -> str:
    system = f"""你是 MySQL 8 专家。根据库表结构生成一条可执行的 SELECT 语句。
规则：
- 只使用下列表与字段，不要臆造表名
- 必须包含 LIMIT，且 LIMIT 不超过 {max_rows}
- 只输出 SQL，用 ```sql 代码块包裹
- 不要解释

库表结构：
{schema_text}
"""
    raw = chat_for_sql(model, system, question, temperature=0.1)
    sql = extract_sql_from_llm(raw)
    if not sql.upper().startswith('SELECT'):
        sql = extract_sql_from_llm(raw.replace('```', ''))
    return sql


def _extract_json_object(text: str) -> dict | None:
    text = (text or '').strip()
    if not text:
        return None
    fence = re.search(r'```(?:json)?\s*([\s\S]*?)```', text, re.I)
    if fence:
        text = fence.group(1).strip()
    start = text.find('{')
    end = text.rfind('}')
    if start < 0 or end <= start:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def generate_analysis(
    model: Nl2sqlModel,
    question: str,
    columns: list[str],
    rows: list[list],
) -> dict:
    """LLM-2：根据查询结果生成分析结论与建议追问。失败时返回空字段，不阻断主流程。"""
    empty = {'analysis': '', 'suggestFollowups': []}
    if not rows:
        return {**empty, 'analysis': '查询结果为空，暂无分析结论。'}
    preview = rows[:50]
    data_text = json.dumps({'columns': columns, 'rows': preview}, ensure_ascii=False)
    system = """你是企业数据分析助手。根据用户问题和 SQL 查询结果，输出简洁中文分析。
要求：
- analysis：2～5 句，指出关键发现、趋势或异常
- suggestFollowups：2～3 个用户可继续追问的中文短句
只输出 JSON，格式：{"analysis":"...","suggestFollowups":["...","..."]}"""
    user = f'用户问题：{question}\n\n查询结果（最多 50 行）：\n{data_text}'
    try:
        raw = chat_for_sql(model, system, user, temperature=0.4)
        parsed = _extract_json_object(raw)
        if not parsed:
            return empty
        analysis = str(parsed.get('analysis', '')).strip()
        followups = parsed.get('suggestFollowups') or parsed.get('suggest_followups') or []
        if isinstance(followups, str):
            followups = [followups]
        followups = [str(x).strip() for x in followups if str(x).strip()][:3]
        return {'analysis': analysis, 'suggestFollowups': followups}
    except Exception:
        return empty
