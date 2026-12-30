from dataclasses import dataclass
from importlib import resources
from typing import Iterable, Iterator, List, Optional

import dacite
import fnmatch
import json
import logging
import os

from networkx import MultiDiGraph
import requests
from stix2 import MemoryStore

from stix2graph import stix, graph_converter
from stix2graph.graph_converter import GraphConfig
from stix2graph.edge_extractors import EdgeExtractor
from stix2graph.files import get_real_path

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Dataset:
    """
    A STIX 2 bundle that can be loaded from a local file (`path`) or a URL (`url`).
    """
    name: str
    short_name: str
    path: Optional[str] = None
    url: Optional[str] = None
    priority: int = 0
    attack_version: Optional[str] = None

    def has_matching_name(self, name: str) -> bool:
        """
        Returns True if `name` matches the dataset's name or short name.
        
        `name` can contain UNIX style wildcards (`*`, `?`, `[seq]`, and `[!seq]`)
        """
        name = name.lower()
        found = {
            self.name.lower(),
            self.short_name.lower()
        }
        if '*' in name:
            return any(fnmatch.fnmatch(f, name) for f in found)
        else:
            return any(f == name for f in found)

    def get_directed_graph(
            self, 
            edge_extractor: Optional[EdgeExtractor] = None, 
            graph_config: Optional[GraphConfig] = None,
            priority: int = 0) -> MultiDiGraph:
        """
        Generates a directed graph from the dataset.

        Args:
            edge_extractor: Defines how to extract edges from a list of STIX 2 objects.
            graph_config: Defines how to build the graph from the extracted edges.
            priority: The priority to assign to the generated graph.

        Returns:
            A `networkx.MultiDiGraph` representing the dataset.
        """
        data_source = self.get_stix_datastore()
        return graph_converter.get_graph_from_data_source(
            data_source=data_source,
            edge_extractor=edge_extractor,
            graph_config=graph_config,
            priority=priority
        )

    def get_stix_datastore(self) -> MemoryStore:
        """
        Get a STIX 2 datastore from the local file, downloading it if it's missing.
        """
        return stix.get_datastore(self.get_source())

    def get_source(self) -> str:
        """
        Get the path or URL to load the dataset from.

        If the dataset has a path, but the file is missing, it's downloaded to that path. If it has no path, it isn't saved.
        """
        path = get_real_path(self.path) if self.path else None
        if path and os.path.exists(path):
            return path

        if not self.url:
            raise FileNotFoundError(f"cannot load {self.short_name} - no local file (path: {path}) and no URL to download it from")

        if not path:
            return self.url

        self._download(path)
        return path

    def _download(self, path: str) -> None:
        logger.info('Downloading %s from %s', self.short_name, self.url)
        response = requests.get(self.url)
        response.raise_for_status()
        bundle = response.json()
        if not isinstance(bundle, dict) or bundle.get('type') != 'bundle':
            raise ValueError(f"cannot load {self.short_name} - not a STIX 2 bundle: {self.url}")

        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            with open(path, 'wb') as f:
                f.write(response.content)
        except BaseException:
            # Don't leave a partial file behind, since it would be used next time
            if os.path.exists(path):
                os.remove(path)
            raise
        logger.info('Saved %s to %s', self.short_name, path)


@dataclass()
class Datasets:
    datasets: List[Dataset]

    def get_dataset(self, name: Optional[str] = None) -> Dataset:
        if name:
            for dataset in self.datasets:
                if dataset.has_matching_name(name):
                    return dataset
            raise ValueError(f"No dataset found with name matching '{name}'")
        if self.datasets:
            return self.datasets[0]
        raise ValueError("No datasets available")

    def iter_datasets(self, names: Optional[Iterable[str]] = None) -> Iterator[Dataset]:
        for dataset in self.datasets:
            if not names or any(dataset.has_matching_name(name) for name in names):
                yield dataset
    
    def __iter__(self) -> Iterator[Dataset]:
        yield from self.datasets


def get_bundled_dataset_lists() -> List[str]:
    """
    Get the names of the dataset lists that are included in the package (e.g. `latest`).
    """
    files = resources.files('stix2graph').joinpath('datasets').iterdir()
    return sorted(f.name.removesuffix('.json') for f in files if f.name.endswith('.json'))


def read_datasets(path: str) -> Datasets:
    """
    Read a list of datasets from a JSON file, or from a list that's included in the package.

    Args:
        path: Path to a JSON file, or the name of a bundled list (e.g. `latest`), which takes precedence.
    """
    if path in get_bundled_dataset_lists():
        content = resources.files('stix2graph').joinpath('datasets', f'{path}.json').read_text(encoding='utf-8')
    else:
        with open(get_real_path(path), encoding='utf-8') as f:
            content = f.read()
    return Datasets(datasets=[_parse_dataset(entry) for entry in json.loads(content)])


def resolve_source(source: str, dataset_index: Optional[str] = None) -> str:
    """
    Resolve a URL, local file path, or dataset into a path or URL that a STIX 2 bundle can be loaded from.

    URLs and files that exist are returned as is, without reading the dataset index. Otherwise, `source` must match the
    name, short name, or path of exactly one dataset, which is downloaded if it has a path and the file is missing.

    Args:
        source: URL, local file path, or dataset name, short name, or path. Names can contain wildcards.
        dataset_index: Path to a JSON file containing a list of datasets, or the name of a bundled list. Required if
            `source` is a dataset.

    Raises:
        FileNotFoundError: If `source` isn't a file, and the dataset index doesn't exist, or wasn't provided.
        ValueError: If `source` doesn't match exactly one dataset.
    """
    if source.startswith(('http://', 'https://')):
        return source

    path = get_real_path(source)
    if os.path.isfile(path):
        return path

    bundled_lists = get_bundled_dataset_lists()
    if dataset_index is None:
        raise FileNotFoundError(
            f"'{source}' is not a file - to use a dataset, a dataset index is required: local file path, or name of a "
            f"bundled list ({', '.join(bundled_lists)})"
        )
    if dataset_index not in bundled_lists and not os.path.isfile(get_real_path(dataset_index)):
        raise FileNotFoundError(
            f"'{source}' is not a file, and cannot look it up as a dataset - dataset index not found: {dataset_index} "
            f"(bundled lists: {', '.join(bundled_lists)})"
        )

    matches = [
        d for d in read_datasets(dataset_index)
        if d.has_matching_name(source) or (d.path and get_real_path(d.path) == path)
    ]
    if not matches:
        raise ValueError(f"'{source}' is not a file, or a dataset in {dataset_index}")
    if len(matches) > 1:
        names = '\n'.join(f'  {d.short_name}' for d in matches)
        raise ValueError(f"'{source}' matches {len(matches)} datasets in {dataset_index}:\n{names}")
    return matches[0].get_source()


def _parse_dataset(entry: dict) -> Dataset:
    return dacite.from_dict(Dataset, entry)
