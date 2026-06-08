from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views.user_view import UserViewSet
from .views.role_view import RoleViewSet
from .views.menu_view import MenuViewSet
from .views.permission_view import PermissionViewSet
from .views.department_view import DepartmentViewSet
from .views.log_view import LogViewSet
from .views.config_view import ConfigViewSet
from .views.dict_view import DictTypeViewSet, DictDataViewSet
from .views.ai_view import AiViewSet
from .views.notification_view import NotificationViewSet
from .views.nl2sql_model_view import Nl2sqlModelViewSet
from .views.nl2sql_datasource_view import Nl2sqlDatasourceViewSet
from .views.nl2sql_query_view import Nl2sqlHistoryViewSet, Nl2sqlQueryViewSet

router = DefaultRouter()
router.register(r'user', UserViewSet, basename='user')
router.register(r'role', RoleViewSet, basename='role')
router.register(r'menu', MenuViewSet, basename='menu')
router.register(r'permission', PermissionViewSet, basename='permission')
router.register(r'department', DepartmentViewSet, basename='department')
router.register(r'log', LogViewSet, basename='log')
router.register(r'config', ConfigViewSet, basename='config')
router.register(r'dict-type', DictTypeViewSet, basename='dict-type')
router.register(r'dict-data', DictDataViewSet, basename='dict-data')
router.register(r'ai', AiViewSet, basename='ai')
router.register(r'notification', NotificationViewSet, basename='notification')
router.register(r'nl2sql/model', Nl2sqlModelViewSet, basename='nl2sql-model')
router.register(r'nl2sql/datasource', Nl2sqlDatasourceViewSet, basename='nl2sql-datasource')
router.register(r'nl2sql/history', Nl2sqlHistoryViewSet, basename='nl2sql-history')
router.register(r'nl2sql/query', Nl2sqlQueryViewSet, basename='nl2sql-query')

urlpatterns = [
    path('', include(router.urls)),
]
