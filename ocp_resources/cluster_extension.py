# Generated using https://github.com/RedHatQE/openshift-python-wrapper/blob/main/class_generator/README.md


from typing import Any

from ocp_resources.exceptions import MissingRequiredArgumentError
from ocp_resources.resource import Resource


class ClusterExtension(Resource):
    """
    ClusterExtension is the Schema for the clusterextensions API
    """

    api_group: str = Resource.ApiGroup.OLM_OPERATORFRAMEWORK_IO

    def __init__(
        self,
        config: dict[str, Any] | None = None,
        install: dict[str, Any] | None = None,
        namespace: str | None = None,
        progress_deadline_minutes: int | None = None,
        service_account: dict[str, Any] | None = None,
        source: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        r"""
        Args:
            config (dict[str, Any]): config is optional and specifies bundle-specific configuration.
              Configuration is bundle-specific and a bundle may provide a
              configuration schema. When not specified, the default
              configuration of the resolved bundle is used.  config is validated
              against a configuration schema provided by the resolved bundle. If
              the bundle does not provide a configuration schema the bundle is
              deemed to not be configurable. More information on how to
              configure bundles can be found in the OLM documentation associated
              with your current OLM version.

            install (dict[str, Any]): install is optional and configures installation options for the
              ClusterExtension, such as the pre-flight check configuration.

            namespace (str): namespace specifies a Kubernetes namespace.  It designates the default
              namespace where namespace-scoped resources for the extension are
              applied to.  namespace is optional. When set, it must reference an
              existing namespace on the cluster. When omitted, operator-
              controller resolves and creates a managed namespace from the
              bundle's metadata. Whether namespace is set or omitted is fixed at
              creation time and cannot be changed afterwards.  The namespace
              field follows the DNS label standard as defined in [RFC 1123]. It
              must contain only lowercase alphanumeric characters or hyphens
              (-), start and end with an alphanumeric character, and be no
              longer than 63 characters.  [RFC 1123]:
              https://tools.ietf.org/html/rfc1123

            progress_deadline_minutes (int): progressDeadlineMinutes is an optional field that defines the maximum
              period of time in minutes after which an installation should be
              considered failed and require manual intervention. This
              functionality is disabled when no value is provided. The minimum
              period is 10 minutes, and the maximum is 720 minutes (12 hours).

            service_account (dict[str, Any]): serviceAccount is a deprecated field and is completely ignored. OLMv1
              is a single-tenant system where users with ClusterExtension write
              access are effectively delegated cluster-admin trust. The
              operator-controller runs with cluster-admin privileges and uses
              its own service account for all cluster interactions.  Deprecated:
              serviceAccount is no longer used and will be removed in a future
              release.

            source (dict[str, Any]): source is required and selects the installation source of content for
              this ClusterExtension. Set the sourceType field to perform the
              selection.  Catalog is currently the only implemented sourceType.
              Setting sourceType to "Catalog" requires the catalog field to also
              be defined.  Below is a minimal example of a source definition (in
              yaml):  source:   sourceType: Catalog   catalog:     packageName:
              example-package

        """
        super().__init__(**kwargs)

        self.config = config
        self.install = install
        self.namespace = namespace
        self.progress_deadline_minutes = progress_deadline_minutes
        self.service_account = service_account
        self.source = source

    def to_dict(self) -> None:

        super().to_dict()

        if not self.kind_dict and not self.yaml_file:
            if self.source is None:
                raise MissingRequiredArgumentError(argument="self.source")

            self.res["spec"] = {}
            _spec = self.res["spec"]

            _spec["source"] = self.source

            if self.config is not None:
                _spec["config"] = self.config

            if self.install is not None:
                _spec["install"] = self.install

            if self.namespace is not None:
                _spec["namespace"] = self.namespace

            if self.progress_deadline_minutes is not None:
                _spec["progressDeadlineMinutes"] = self.progress_deadline_minutes

            if self.service_account is not None:
                _spec["serviceAccount"] = self.service_account

    # End of generated code
