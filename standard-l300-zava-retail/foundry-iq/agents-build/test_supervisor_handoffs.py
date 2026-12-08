import importlib
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from azure.ai.projects.models import (
    AgentEndpointConfig,
    PromptAgentDefinition,
    ProtocolConfiguration,
    ResponsesProtocolConfiguration,
)
from azure.core.exceptions import ResourceNotFoundError

handoffs = importlib.import_module("03_enable_supervisor_handoffs")
runner = importlib.import_module("run_zava_workflow")


class SupervisorHandoffTests(unittest.TestCase):
    def setUp(self):
        self.project = MagicMock()
        self.version = SimpleNamespace(
            definition=PromptAgentDefinition(model="demo-model", instructions="Return only the agent name.", tools=[]),
            metadata={"demo": "zava"},
        )
        self.supervisor = SimpleNamespace(versions={"latest": self.version})
        self.classifier_exists = False

        def get_agent(name):
            if name == handoffs.SUPERVISOR_NAME:
                return self.supervisor
            if name == handoffs.CLASSIFIER_NAME:
                if self.classifier_exists:
                    return SimpleNamespace()
                raise ResourceNotFoundError("missing")
            return SimpleNamespace(agent_endpoint=AgentEndpointConfig(
                protocol_configuration=ProtocolConfiguration(responses=ResponsesProtocolConfiguration()),
            ))

        self.project.agents.get.side_effect = get_agent
        self.project.agents.create_version.return_value = SimpleNamespace(name="demo", version="2")
        self.credential = MagicMock()
        self.credential.get_token.return_value.token = "test-token"

    def enable(self):
        response = MagicMock()
        response.json.return_value = {"id": "/connections/test-a2a"}
        with patch.object(handoffs, "require_env", side_effect=lambda name: name.lower()), \
                patch.object(handoffs.requests, "put", return_value=response) as put:
            handoffs.enable_handoffs(
                self.project, self.credential, "https://demo.services.ai.azure.com/api/projects/demo-project",
            )
        return put

    def test_preserves_router_and_uses_delegated_a2a_without_removing_responses(self):
        put = self.enable()
        versions = self.project.agents.create_version.call_args_list
        self.assertEqual(versions[0].kwargs["agent_name"], handoffs.CLASSIFIER_NAME)
        self.assertIs(versions[0].kwargs["definition"], self.version.definition)
        definition = versions[-1].kwargs["definition"]
        self.assertEqual(versions[-1].kwargs["agent_name"], handoffs.SUPERVISOR_NAME)
        self.assertEqual(definition.model, "demo-model")
        self.assertEqual([tool.type for tool in definition.tools], ["a2a"] * 3)
        self.assertIn("A2A tool call", definition.instructions)
        for update in self.project.agents.update_details.call_args_list:
            protocols = update.kwargs["agent_endpoint"].protocol_configuration
            self.assertIsNotNone(protocols.responses)
            self.assertIsNotNone(protocols.a2a)
        self.assertEqual(put.call_count, 3)
        for call in put.call_args_list:
            properties = call.kwargs["json"]["properties"]
            self.assertEqual(properties["authType"], "UserEntraToken")
            self.assertEqual(properties["audience"], "https://ai.azure.com")
            self.assertTrue(properties["target"].endswith("/endpoint/protocols/a2a"))

    def test_existing_classifier_is_not_overwritten(self):
        self.classifier_exists = True
        self.enable()
        self.assertEqual(self.project.agents.create_version.call_count, 1)
        self.assertEqual(
            self.project.agents.create_version.call_args.kwargs["agent_name"], handoffs.SUPERVISOR_NAME,
        )

    def test_does_not_replace_a_tool_using_supervisor_when_classifier_missing(self):
        self.version.definition.tools = [{"type": "function", "name": "existing-tool"}]
        with self.assertRaisesRegex(RuntimeError, "Cannot preserve a classifier"):
            self.enable()
        self.project.agents.update_details.assert_not_called()
        self.project.agents.create_version.assert_not_called()

    def test_cli_uses_explicit_preserved_router_then_specialist(self):
        with patch.object(runner, "invoke_foundry_agent", side_effect=[
            ("router-id", "Retail-Sales-Associate-Agent", []),
            ("specialist-id", "Grounded catalog answer", ["mcp_call:knowledge_base_retrieve"]),
        ]) as invoke:
            runner.run_single(self.project, "paint question", 1, handoffs.CLASSIFIER_NAME)
        self.assertEqual(invoke.call_args_list[0].args[1], handoffs.CLASSIFIER_NAME)
        self.assertEqual(invoke.call_args_list[1].args[1], "Retail-Sales-Associate-Agent")

    def test_invalid_cli_route_fails_without_calling_a_specialist(self):
        with patch.object(runner, "invoke_foundry_agent", return_value=("id", "not-a-route", [])) as invoke:
            with self.assertRaisesRegex(RuntimeError, "Unexpected route"):
                runner.run_single(self.project, "question", 1)
        self.assertEqual(invoke.call_count, 1)


if __name__ == "__main__":
    unittest.main()
