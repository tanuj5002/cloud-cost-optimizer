from pathlib import Path

class CostOptimizerError(Exception):
    message : str
    stage : str
    def __init__(self, message : str, stage : str | None = None):
        super().__init__(message)
        self.message=message
        self.stage=stage

class ConfigError(CostOptimizerError):
    pass

class LLMError(CostOptimizerError):
    status_code : str
    retryable : bool = True
    def is_transient(self):
        if(self.status_code == "501"):
            self.retryable = False
        
    def __init__(self,status_code : str, message, stage = None):
        self.status_code = status_code
        super().__init__(message, stage)

class JSONExtractionError(CostOptimizerError):
    pass

class SchemaValidationError(CostOptimizerError):
    pass

class SemanticValidationError(CostOptimizerError):
    pass

class ArtifactError(CostOptimizerError):
    path:Path
    operation:str
    def __init__(self, message, path: Path, operation:str, stage = None):
        super().__init__(message, stage)
        self.path = path
        self.operation = operation

class StageError(CostOptimizerError):
    pass