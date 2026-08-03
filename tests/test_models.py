from deployment_intelligence_mcp.core.models import Deployment, GraphNode, NodeType, Service, Workflow


def test_graph_node_model():
    node = GraphNode(id="workflow-1", type=NodeType.WORKFLOW, name="build-and-deploy")

    assert node.id == "workflow-1"
    assert node.type == NodeType.WORKFLOW
    assert node.name == "build-and-deploy"


def test_workflow_and_service_models():
    workflow = Workflow(id="w-1", name="ci")
    service = Service(id="s-1", name="app-service", type="web")
    deployment = Deployment(id="d-1", name="production", cluster="k8s", namespace="default")

    assert workflow.name == "ci"
    assert service.type == "web"
    assert deployment.cluster == "k8s"
