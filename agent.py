import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import uuid


class Tool:
    """Base class for agent tools"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def execute(self, *args, **kwargs) -> Any:
        """Execute the tool"""
        raise NotImplementedError
    
    def __repr__(self) -> str:
        return f"Tool({self.name})"


class Memory:
    """Agent memory for storing conversation history and context"""
    
    def __init__(self, max_size: int = 100):
        self.history: List[Dict[str, Any]] = []
        self.max_size = max_size
        self.context: Dict[str, Any] = {}
    
    def add(self, role: str, content: str, metadata: Optional[Dict] = None):
        """Add message to memory"""
        message = {
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "content": content,
            "metadata": metadata or {}
        }
        self.history.append(message)
        
        # Keep memory bounded
        if len(self.history) > self.max_size:
            self.history.pop(0)
    
    def get_history(self) -> List[Dict]:
        """Get conversation history"""
        return self.history.copy()
    
    def clear(self):
        """Clear memory"""
        self.history.clear()
        self.context.clear()
    
    def set_context(self, key: str, value: Any):
        """Set context variable"""
        self.context[key] = value
    
    def get_context(self, key: str, default: Any = None) -> Any:
        """Get context variable"""
        return self.context.get(key, default)


class Agent:
    """Autonomous Agent Framework"""
    
    def __init__(self, name: str, system_prompt: str = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.system_prompt = system_prompt or f"You are {name}, a helpful agent."
        self.memory = Memory()
        self.tools: Dict[str, Tool] = {}
        self.state = "idle"
        self.created_at = datetime.now()
    
    def register_tool(self, tool: Tool):
        """Register a tool with the agent"""
        self.tools[tool.name] = tool
        print(f"[{self.name}] Registered tool: {tool.name}")
    
    def list_tools(self) -> List[str]:
        """List available tools"""
        return list(self.tools.keys())
    
    def use_tool(self, tool_name: str, *args, **kwargs) -> Any:
        """Use a registered tool"""
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found")
        
        tool = self.tools[tool_name]
        result = tool.execute(*args, **kwargs)
        
        # Log tool usage in memory
        self.memory.add(
            "tool",
            f"Used {tool_name}",
            {"args": args, "kwargs": kwargs, "result": str(result)}
        )
        
        return result
    
    def think(self, task: str) -> str:
        """Agent reasoning step"""
        self.state = "thinking"
        self.memory.add("user", task)
        
        # Simulate thinking process
        thought = f"Task: {task}\nAvailable tools: {', '.join(self.list_tools()) or 'None'}\nPlan: Execute task step by step."
        self.memory.add("assistant", thought)
        
        self.state = "ready"
        return thought
    
    def execute_task(self, task: str) -> Dict[str, Any]:
        """Execute a task"""
        print(f"\n[{self.name}] Starting task: {task}")
        self.state = "executing"
        
        # Thinking phase
        thought = self.think(task)
        print(f"[{self.name}] Thinking: {thought[:100]}...")
        
        # Execute phase
        result = {
            "agent_id": self.id,
            "agent_name": self.name,
            "task": task,
            "status": "completed",
            "timestamp": datetime.now().isoformat(),
            "memory_entries": len(self.memory.get_history())
        }
        
        self.state = "idle"
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "id": self.id,
            "name": self.name,
            "state": self.state,
            "tools": self.list_tools(),
            "memory_size": len(self.memory.get_history()),
            "uptime_seconds": (datetime.now() - self.created_at).total_seconds()
        }
    
    def __repr__(self) -> str:
        return f"Agent(name={self.name}, id={self.id[:8]}..., state={self.state})"


# Example tools
class CalculatorTool(Tool):
    """Simple calculator tool"""
    
    def __init__(self):
        super().__init__("calculator", "Perform mathematical calculations")
    
    def execute(self, expression: str) -> float:
        try:
            result = eval(expression)
            return result
        except Exception as e:
            return f"Error: {str(e)}"


class InfoTool(Tool):
    """Tool to provide information"""
    
    def __init__(self):
        super().__init__("info", "Provide information about a topic")
    
    def execute(self, topic: str) -> str:
        info_db = {
            "python": "Python is a high-level programming language.",
            "agent": "An agent is an autonomous system that can perceive and act.",
            "ai": "Artificial Intelligence is the simulation of human intelligence."
        }
        return info_db.get(topic.lower(), f"No information available for '{topic}'")


if __name__ == "__main__":
    # Create an agent
    agent = Agent(name="AssistantBot")
    
    # Register tools
    agent.register_tool(CalculatorTool())
    agent.register_tool(InfoTool())
    
    # Display agent status
    print(f"Agent Status: {agent.get_status()}")
    
    # Execute a task
    result = agent.execute_task("Calculate 2+2 and provide info about AI")
    print(f"\nTask Result: {json.dumps(result, indent=2)}")
    
    # Use tools
    print(f"\n[{agent.name}] Calculation result: {agent.use_tool('calculator', '10 * 5')}")
    print(f"[{agent.name}] Info: {agent.use_tool('info', 'python')}")
    
    # Show memory
    print(f"\nMemory ({len(agent.memory.get_history())} entries):")
    for entry in agent.memory.get_history()[-3:]:
        print(f"  - {entry['role']}: {entry['content'][:50]}")
