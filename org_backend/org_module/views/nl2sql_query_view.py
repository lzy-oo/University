import json

from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..models import Nl2sqlQueryHistory
from ..nl2sql_serializers import Nl2sqlQueryHistorySerializer
from ..export_util import excel_response
from ..nl2sql_service import run_nl2sql_query
from .base import BaseReadOnlyViewSet
from .permission_mixin import ActionPermissionMixin


class Nl2sqlHistoryViewSet(BaseReadOnlyViewSet):
    queryset = Nl2sqlQueryHistory.objects.all()
    serializer_class = Nl2sqlQueryHistorySerializer
    filterset_fields = ['status', 'is_favorite']
    search_fields = ['question', 'generated_sql']
    action_permissions = {
        'list': 'nl2sql:view',
        'retrieve': 'nl2sql:view',
        'favorite': 'nl2sql:view',
        'export': 'nl2sql:export',
        'options': 'nl2sql:view',
    }

    def get_queryset(self):
        qs = Nl2sqlQueryHistory.objects.select_related('datasource', 'model').order_by('-create_time')
        uid = getattr(self.request.user, 'id', None)
        if uid:
            qs = qs.filter(user_id=uid)
        return qs

    @action(detail=True, methods=['put'])
    def favorite(self, request, pk=None):
        row = self.get_object()
        row.is_favorite = bool(request.data.get('isFavorite', not row.is_favorite))
        row.save(update_fields=['is_favorite'])
        return Response({'code': 200, 'message': '已更新收藏', 'data': {'isFavorite': row.is_favorite}})

    @action(detail=True, methods=['get'])
    def export(self, request, pk=None):
        row = self.get_object()
        preview = row.result_preview or {}
        columns = preview.get('columns', [])
        rows = preview.get('rows', [])
        analysis = preview.get('analysis', '')
        payload = {
            'question': row.question,
            'sql': row.generated_sql,
            'analysis': analysis,
            'suggestFollowups': preview.get('suggestFollowups', []),
            'columns': columns,
            'rows': rows,
        }
        # 勿用 format：DRF 将其作为内容协商参数，xlsx/markdown 会 404
        fmt = (
            request.query_params.get('fileType')
            or request.query_params.get('file_type')
            or request.query_params.get('format', 'json')
        )
        if fmt == 'xlsx':
            return excel_response(f'nl2sql_{row.id}.xlsx', columns, rows)
        if fmt == 'json':
            resp = HttpResponse(
                json.dumps(payload, ensure_ascii=False, indent=2),
                content_type='application/json; charset=utf-8',
            )
            resp['Content-Disposition'] = f'attachment; filename="nl2sql_{row.id}.json"'
            return resp
        if fmt == 'markdown':
            lines = [
                '# NL2SQL 查询结果',
                '',
                f'**问题**：{row.question}',
                '',
                '**SQL**：',
                '```sql',
                row.generated_sql or '',
                '```',
                '',
            ]
            if analysis:
                lines.extend([f'**分析结论**：{analysis}', ''])
            followups = preview.get('suggestFollowups') or []
            if followups:
                lines.append('**建议追问**：')
                for item in followups:
                    lines.append(f'- {item}')
                lines.append('')
            if columns:
                lines.append('| ' + ' | '.join(columns) + ' |')
                lines.append('| ' + ' | '.join(['---'] * len(columns)) + ' |')
                for r in rows:
                    cells = [str(c) if c is not None else '' for c in r]
                    lines.append('| ' + ' | '.join(cells) + ' |')
            md = '\n'.join(lines)
            resp = HttpResponse(md, content_type='text/markdown; charset=utf-8')
            resp['Content-Disposition'] = f'attachment; filename="nl2sql_{row.id}.md"'
            return resp
        return Response({'code': 400, 'message': 'fileType 仅支持 json、xlsx 或 markdown'}, status=400)


class Nl2sqlQueryViewSet(ActionPermissionMixin, viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    action_permissions = {
        'execute': 'nl2sql:run',
        'options': 'nl2sql:run',
    }

    @action(detail=False, methods=['post'])
    def execute(self, request):
        data = request.data
        ds_id = data.get('datasourceId') or data.get('datasource_id')
        model_id = data.get('modelId') or data.get('model_id')
        question = data.get('question', '')
        chart_type = data.get('chartType') or data.get('chart_type') or 'table'
        if not ds_id or not model_id:
            return Response({'code': 400, 'message': '请选择数据源和模型'}, status=400)
        try:
            result = run_nl2sql_query(
                user_id=request.user.id,
                datasource_id=int(ds_id),
                model_id=int(model_id),
                question=question,
                chart_type=chart_type,
            )
            return Response({'code': 200, 'message': '查询成功', 'data': result})
        except ValueError as e:
            return Response({'code': 400, 'message': str(e)}, status=400)
