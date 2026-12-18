from __future__ import annotations

import httpx

from aiql._generated.resources import (
    AccountResource,
    ApiKeysResource,
    ArtifactsResource,
    AsyncAccountResource,
    AsyncApiKeysResource,
    AsyncArtifactsResource,
    AsyncAutomationsResource,
    AsyncConnectionsResource,
    AsyncConnectorsResource,
    AsyncDocumentsResource,
    AsyncEventsResource,
    AsyncIssuesResource,
    AsyncKnowledgeResource,
    AsyncMembersResource,
    AsyncOpenaiResource,
    AsyncOperationsResource,
    AsyncReleasesResource,
    AsyncSculptResource,
    AsyncServiceAccountsResource,
    AsyncSessionsResource,
    AsyncSkillsResource,
    AsyncSlicesResource,
    AsyncSourcesResource,
    AsyncToolsResource,
    AsyncUsageResource,
    AsyncWebhooksResource,
    AsyncWorkspacesResource,
    AutomationsResource,
    ConnectionsResource,
    ConnectorsResource,
    DocumentsResource,
    EventsResource,
    IssuesResource,
    KnowledgeResource,
    MembersResource,
    OpenaiResource,
    OperationsResource,
    ReleasesResource,
    SculptResource,
    ServiceAccountsResource,
    SessionsResource,
    SkillsResource,
    SlicesResource,
    SourcesResource,
    ToolsResource,
    UsageResource,
    WebhooksResource,
    WorkspacesResource,
)
from aiql._http import DEFAULT_MAX_RETRIES, AsyncHTTPClient, SyncHTTPClient


class AiQL:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        workspace: str | None = None,
        version: str | None = None,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float = 60.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._http = SyncHTTPClient(
            api_key=api_key,
            base_url=base_url,
            workspace=workspace,
            version=version,
            max_retries=max_retries,
            timeout=timeout,
            http_client=http_client,
        )
        self.account = AccountResource(self._http)
        self.api_keys = ApiKeysResource(self._http)
        self.workspaces = WorkspacesResource(self._http)
        self.members = MembersResource(self._http)
        self.service_accounts = ServiceAccountsResource(self._http)
        self.sources = SourcesResource(self._http)
        self.documents = DocumentsResource(self._http)
        self.knowledge = KnowledgeResource(self._http)
        self.tools = ToolsResource(self._http)
        self.openai = OpenaiResource(self._http)
        self.sessions = SessionsResource(self._http)
        self.artifacts = ArtifactsResource(self._http)
        self.operations = OperationsResource(self._http)
        self.events = EventsResource(self._http)
        self.webhooks = WebhooksResource(self._http)
        self.connections = ConnectionsResource(self._http)
        self.connectors = ConnectorsResource(self._http)
        self.sculpt = SculptResource(self._http)
        self.releases = ReleasesResource(self._http)
        self.issues = IssuesResource(self._http)
        self.slices = SlicesResource(self._http)
        self.skills = SkillsResource(self._http)
        self.automations = AutomationsResource(self._http)
        self.usage = UsageResource(self._http)

    @property
    def aiql_version(self) -> str | None:
        return self._http.aiql_version

    @property
    def aiql_latest_version(self) -> str | None:
        return self._http.aiql_latest_version

    @property
    def request_id(self) -> str | None:
        return self._http.request_id

    @property
    def rate_limit(self) -> str | None:
        return self._http.rate_limit

    @property
    def rate_limit_policy(self) -> str | None:
        return self._http.rate_limit_policy

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> AiQL:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()


class AsyncAiQL:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        workspace: str | None = None,
        version: str | None = None,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float = 60.0,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._http = AsyncHTTPClient(
            api_key=api_key,
            base_url=base_url,
            workspace=workspace,
            version=version,
            max_retries=max_retries,
            timeout=timeout,
            http_client=http_client,
        )
        self.account = AsyncAccountResource(self._http)
        self.api_keys = AsyncApiKeysResource(self._http)
        self.workspaces = AsyncWorkspacesResource(self._http)
        self.members = AsyncMembersResource(self._http)
        self.service_accounts = AsyncServiceAccountsResource(self._http)
        self.sources = AsyncSourcesResource(self._http)
        self.documents = AsyncDocumentsResource(self._http)
        self.knowledge = AsyncKnowledgeResource(self._http)
        self.tools = AsyncToolsResource(self._http)
        self.openai = AsyncOpenaiResource(self._http)
        self.sessions = AsyncSessionsResource(self._http)
        self.artifacts = AsyncArtifactsResource(self._http)
        self.operations = AsyncOperationsResource(self._http)
        self.events = AsyncEventsResource(self._http)
        self.webhooks = AsyncWebhooksResource(self._http)
        self.connections = AsyncConnectionsResource(self._http)
        self.connectors = AsyncConnectorsResource(self._http)
        self.sculpt = AsyncSculptResource(self._http)
        self.releases = AsyncReleasesResource(self._http)
        self.issues = AsyncIssuesResource(self._http)
        self.slices = AsyncSlicesResource(self._http)
        self.skills = AsyncSkillsResource(self._http)
        self.automations = AsyncAutomationsResource(self._http)
        self.usage = AsyncUsageResource(self._http)

    @property
    def aiql_version(self) -> str | None:
        return self._http.aiql_version

    @property
    def aiql_latest_version(self) -> str | None:
        return self._http.aiql_latest_version

    @property
    def request_id(self) -> str | None:
        return self._http.request_id

    @property
    def rate_limit(self) -> str | None:
        return self._http.rate_limit

    @property
    def rate_limit_policy(self) -> str | None:
        return self._http.rate_limit_policy

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> AsyncAiQL:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()
