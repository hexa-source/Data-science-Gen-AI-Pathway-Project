

from datetime import datetime
import pandas as pd
from pathlib import Path


class Context:

    """
    Stores datasets, active dataset information, operation results
    and metadata between OWLIX terminal commands.
    """

    def __init__(self):

        # Dataset registry
        self.dataframes = {}

        # Active dataset
        self.active_dataframe = None
        self.active_dataframe_name = None

        # Last operation result
        self.last_result = None

        # Metadata associated with the last result
        self.result_metadata = {}

    # ========================================================
    # DATASET MANAGEMENT
    # ========================================================

    def set_dataframe(self, name, dataframe):
        """Register a dataframe and make it active."""

        self.dataframes[name] = dataframe

        self.active_dataframe = dataframe
        self.active_dataframe_name = name

    def get_dataframe(self, name=None):
        """Retrieve a dataframe by name or return the active dataframe."""

        if name is None:
            return self.active_dataframe

        return self.dataframes.get(name)

    def set_active_dataframe(self, name):
        """Change the active dataframe."""

        if name not in self.dataframes:
            raise KeyError(f"Dataset '{name}' not found.")

        self.active_dataframe = self.dataframes[name]
        self.active_dataframe_name = name

    def remove_dataframe(self, name):
        """Remove a registered dataframe."""

        if name not in self.dataframes:
            raise KeyError(f"Dataset '{name}' not found.")

        del self.dataframes[name]

        if self.active_dataframe_name == name:
            self.active_dataframe = None
            self.active_dataframe_name = None

    def list_dataframes(self):
        """Return registered dataset names."""

        return list(self.dataframes.keys())

    def clear_dataframes(self):
        """Remove all registered datasets."""

        self.dataframes.clear()

        self.active_dataframe = None
        self.active_dataframe_name = None

    def has_dataframe(self):
        """Check whether an active dataframe exists."""

        return self.active_dataframe is not None

    # ========================================================
    # ACTIVE DATASET INFORMATION
    # ========================================================

    def get_active_info(self):
        """Return information about the active dataset."""

        if self.active_dataframe is None:
            return None

        return {
            "name": self.active_dataframe_name,
            "rows": self.active_dataframe.shape[0],
            "columns": self.active_dataframe.shape[1],
            "shape": self.active_dataframe.shape
        }

    # ========================================================
    # DATASET REGISTRY INFORMATION
    # ========================================================

    def get_registry_info(self):
        """Return information about all registered datasets."""

        registry = {}

        for name, dataframe in self.dataframes.items():

            registry[name] = {
                "rows": dataframe.shape[0],
                "columns": dataframe.shape[1],
                "shape": dataframe.shape,
                "active": name == self.active_dataframe_name
            }

        return registry

    # ========================================================
    # OPERATION RESULT MANAGEMENT
    # ========================================================

    def set_last_result(
        self,
        result,
        operation,
        description=None,
        source_dataset=None
    ):
        """Store the latest operation result and its metadata."""

        self.last_result = result

        self.result_metadata = {
            "operation": operation,
            "description": description,
            "source_dataset": (
                source_dataset or self.active_dataframe_name
            ),
            "rows": result.shape[0],
            "columns": result.shape[1],
            "shape": result.shape,
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            )
        }

    def get_last_result(self):
        """Retrieve the most recent operation result."""

        return self.last_result

    def get_result_metadata(self):
        """Retrieve metadata for the most recent operation."""

        return self.result_metadata.copy()

    def has_result(self):
        """Check whether an operation result exists."""

        return self.last_result is not None

    def clear_last_result(self):
        """Clear the last operation result and its metadata."""

        self.last_result = None
        self.result_metadata = {}

    # ========================================================
    # SESSION INFORMATION
    # ========================================================

    def get_session_info(self):
        """Return a summary of the current OWLIX data session."""

        return {
            "active_dataset": self.get_active_info(),
            "registry": self.get_registry_info(),
            "last_result_available": self.has_result(),
            "result_metadata": self.get_result_metadata()
        }



def load_dataframe(filepath):

    """Load dataset based on it file extension."""

    filepath=Path(filepath).expanduser()

    if not filepath.exists():
        raise FileNotFoundError(
            f"File not found {filepath}"
        )
    if not filepath.is_file():
        raise ValueError(
            f"Expected a file, recieved a directory {filepath}"
        )

    extension = filepath.suffix.lower()

    loaders = {
        ".csv": pd.read_csv,
        ".txt": pd.read_csv,
        ".xlsx": pd.read_excel,
        ".xls": pd.read_excel,
        ".json": pd.read_json,
        ".parguet": pd.read_parquet,
        ".feather": pd.read_feather,
        ".pkl": pd.read_pickle,
        ".pickle": pd.read_pickle
    }

    loader = loaders.get(extension)

    if loader is None:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )
    return loader(filepath)



from pathlib import Path


def save_dataframe(df, file_path):

    file_path = Path(file_path).expanduser()

    extension = file_path.suffix.lower()

    savers = {
        ".csv": lambda: df.to_csv(file_path, index=False),
        ".xlsx": lambda: df.to_excel(file_path, index=False),
        ".json": lambda: df.to_json(file_path, orient="records", indent=4),
        ".parquet": lambda: df.to_parquet(file_path, index=False)
    }

    saver = savers.get(extension)

    if saver is None:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    file_path.parent.mkdir(parents=True, exist_ok=True)

    saver()

    return file_path