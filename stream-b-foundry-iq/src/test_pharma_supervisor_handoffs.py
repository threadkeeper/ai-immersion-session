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

handoffs = importlib.import_module("07_enable_pharma_supervisor_handoffs")
runner = importlib.import_module("06_run_agent_workflow")


class PharmaSupervisorHandoffTests(unittest.TestCase):
    def setUp(self):
        self.project = MagicMock()
        self.version = SimpleNamespace(
            definition=PromptAgentDefinition(
                model="gpt-4.1", instructions="Reply with the agent name ONLY.", tools=[],
            ),
            metadata={"demo": "contoso-pharma"},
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
            return SimpleNamespace(
                agent_endpoint=AgentEndpointConfig(
                    protocol_configuration=ProtocolConfiguration(responses=ResponsesProtocolConfiguration()),
                )
            )

        self.project.agents.get.side_effect = get_agent
        self.project.agents.create_version.return_value = SimpleNamespace(name="demo", version="2")
        self.credential = MagicMock()
        self.credential.get_token.return_value.token = "test-token"

    def enable(self):
        response = MagicMock()
        response.json.return_value = {"id": "/connections/pharma-a2a"}
        with patch.object(handoffs, "require_env", side_effect=lambda name: name.lower()), \
                patch.object(handoffs.requests, "put", return_value=response) as put:
            handoffs.enable_handoffs(
                self.project, self.credential, "https://demo.services.ai.azure.com/api/projects/demo-project",
            )
        return put

    def test_preserves_classifier_and_wires_three_delegated_a2a_tools(self):
        put = self.enable()
        versions = self.project.agents.create_version.call_args_list
        self.assertEqual(versions[0].kwargs["agent_name"], handoffs.CLASSIFIER_NAME)
        self.assertIs(versions[0].kwargs["definition"], self.version.definition)
        definition = versions[-1].kwargs["definition"]
        self.assertEqual(versions[-1].kwargs["agent_name"], handoffs.SUPERVISOR_NAME)
        self.assertEqual(definition.model, "gpt-4.1")
        self.assertEqual([tool.type for tool in definition.tools], ["a2a"] * 3)
        self.assertIn("Double-Barrel", definition.instructions)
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

    def test_refuses_to_overwrite_tool_using_supervisor_without_classifier(self):
        self.version.definition.tools = [{"type": "function", "name": "existing-tool"}]
        with self.assertRaisesRegex(RuntimeError, "Cannot preserve a classifier"):
            self.enable()
        self.project.agents.update_details.assert_not_called()
        self.project.agents.create_version.assert_not_called()

    def test_cli_uses_preserved_classifier_then_specialist(self):
        with patch.object(runner, "invoke", side_effect=[
            ("router-id", "Pharma-Cold-Chain-Agent", []),
            ("specialist-id", "Level 2 quarantine brief", ["mcp_call:knowledge_base_retrieve"]),
        ]) as invoke:
            runner.run_one(self.project, "SHP-9002 question", 1, handoffs.CLASSIFIER_NAME)
        self.assertEqual(invoke.call_args_list[0].args[1], handoffs.CLASSIFIER_NAME)
        self.assertEqual(invoke.call_args_list[1].args[1], "Pharma-Cold-Chain-Agent")

    def test_invalid_cli_route_raises_without_calling_specialist(self):
        with patch.object(runner, "invoke", return_value=("id", "None", [])) as invoke:
            with self.assertRaisesRegex(RuntimeError, "Unexpected route"):
                runner.run_one(self.project, "unrelated", 1)
        self.assertEqual(invoke.call_count, 1)


if __name__ == "__main__":
    unittest.main()
