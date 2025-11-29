import os
import json

from crewai import LLM
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import (
	ScrapeWebsiteTool,
	FileReadTool,
	SpiderTool
)
from ux_design_to_figma_file_creator.tools.figma_api_tool import FigmaAPITool
from ux_design_to_figma_file_creator.tools.figma_plugin_spec_generator import FigmaPluginSpecGenerator


@CrewBase
class UxDesignToFigmaFileCreatorCrew:
    """UxDesignToFigmaFileCreator crew"""

    
    @agent
    def ux_research_specialist(self) -> Agent:
        
        return Agent(
            config=self.agents_config["ux_research_specialist"],
            
            
            tools=[				ScrapeWebsiteTool(),
				SpiderTool()],
            reasoning=False,
            max_reasoning_attempts=None,
            inject_date=True,
            allow_delegation=False,
            max_iter=25,
            max_rpm=None,
            
            max_execution_time=None,
            llm=LLM(
                model="openai/gpt-4o-mini",
                temperature=0.7,
            ),
            
        )
    
    @agent
    def information_architecture_designer(self) -> Agent:
        
        return Agent(
            config=self.agents_config["information_architecture_designer"],
            
            
            tools=[				FileReadTool(),
				ScrapeWebsiteTool()],
            reasoning=False,
            max_reasoning_attempts=None,
            inject_date=True,
            allow_delegation=False,
            max_iter=25,
            max_rpm=None,
            
            max_execution_time=None,
            llm=LLM(
                model="openai/gpt-4o-mini",
                temperature=0.7,
            ),
            
        )
    
    @agent
    def ui_ux_design_strategist(self) -> Agent:
        
        return Agent(
            config=self.agents_config["ui_ux_design_strategist"],
            
            
            tools=[				FigmaPluginSpecGenerator(),
 				FigmaAPITool()],
            reasoning=False,
            max_reasoning_attempts=None,
            inject_date=True,
            allow_delegation=False,
            max_iter=25,
            max_rpm=None,
            
            max_execution_time=None,
            llm=LLM(
                model="openai/gpt-4o-mini",
                temperature=0.7,
            ),
            
        )
    

    
    @task
    def conduct_ux_research(self) -> Task:
        return Task(
            config=self.tasks_config["conduct_ux_research"],
            markdown=False,
            
            
        )
    
    @task
    def design_information_architecture(self) -> Task:
        return Task(
            config=self.tasks_config["design_information_architecture"],
            markdown=False,
            
            
        )
    
    @task
    def create_design_specifications(self) -> Task:
        return Task(
            config=self.tasks_config["create_design_specifications"],
            markdown=False,
            
            
        )
    
    @task
    def create_figma_file(self) -> Task:
        return Task(
            config=self.tasks_config["create_figma_file"],
            markdown=False,
            
            
        )
    

    @crew
    def crew(self) -> Crew:
        """Creates the UxDesignToFigmaFileCreator crew"""
        return Crew(
            agents=self.agents,  # Automatically created by the @agent decorator
            tasks=self.tasks,  # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )

    def _load_response_format(self, name):
        with open(os.path.join(self.base_directory, "config", f"{name}.json")) as f:
            json_schema = json.loads(f.read())

        return SchemaConverter.build(json_schema)
