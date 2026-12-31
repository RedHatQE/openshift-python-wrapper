# Generated using https://github.com/RedHatQE/openshift-python-wrapper/blob/main/class_generator/README.md


from typing import Any

from ocp_resources.exceptions import MissingRequiredArgumentError
from ocp_resources.resource import Resource


class ClusterCatalog(Resource):
    """
        ClusterCatalog makes File-Based Catalog (FBC) data available to your cluster.
    For more information on FBC, see https://olm.operatorframework.io/docs/reference/file-based-catalogs/#docs
    """

    api_group: str = Resource.ApiGroup.OLM_OPERATORFRAMEWORK_IO

    def __init__(
        self,
        availability_mode: str | None = None,
        priority: int | None = None,
        source: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        r"""
        Args:
            availability_mode (str): availabilityMode is an optional field that defines how the
              ClusterCatalog is made available to clients on the cluster.
              Allowed values are "Available", "Unavailable", or omitted.  When
              omitted, the default value is "Available".  When set to
              "Available", the catalog contents are unpacked and served over the
              catalog content HTTP server. Clients should consider this
              ClusterCatalog and its contents as usable.  When set to
              "Unavailable", the catalog contents are no longer served over the
              catalog content HTTP server. Treat this the same as if the
              ClusterCatalog does not exist. Use "Unavailable" when you want to
              keep the ClusterCatalog but treat it as if it doesn't exist.

            priority (int): priority is an optional field that defines a priority for this
              ClusterCatalog.  Clients use the ClusterCatalog priority as a tie-
              breaker between ClusterCatalogs that meet their requirements.
              Higher numbers mean higher priority.  Clients decide how to handle
              scenarios where multiple ClusterCatalogs with the same priority
              meet their requirements. Clients should prompt users for
              additional input to break the tie.  When omitted, the default
              priority is 0.  Use negative numbers to specify a priority lower
              than the default. Use positive numbers to specify a priority
              higher than the default.  The lowest possible value is
              -2147483648. The highest possible value is 2147483647.

            source (dict[str, Any]): source is a required field that defines the source of a catalog. A
              catalog contains information on content that can be installed on a
              cluster. The catalog source makes catalog contents discoverable
              and usable by other on-cluster components. These components can
              present the content in a GUI dashboard or install content from the
              catalog on the cluster. The catalog source must contain catalog
              metadata in the File-Based Catalog (FBC) format. For more
              information on FBC, see
              https://olm.operatorframework.io/docs/reference/file-based-
              catalogs/#docs.  Below is a minimal example of a
              ClusterCatalogSpec that sources a catalog from an image:   source:
              type: Image    image:      ref:
              quay.io/operatorhubio/catalog:latest

        """
        super().__init__(**kwargs)

        self.availability_mode = availability_mode
        self.priority = priority
        self.source = source

    def to_dict(self) -> None:

        super().to_dict()

        if not self.kind_dict and not self.yaml_file:
            if self.source is None:
                raise MissingRequiredArgumentError(argument="self.source")

            self.res["spec"] = {}
            _spec = self.res["spec"]

            _spec["source"] = self.source

            if self.availability_mode is not None:
                _spec["availabilityMode"] = self.availability_mode

            if self.priority is not None:
                _spec["priority"] = self.priority

    # End of generated code
