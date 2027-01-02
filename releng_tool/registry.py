# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Callable
from collections.abc import Sequence
from importlib import import_module
from inspect import signature
from releng_tool import __version__ as releng_version
from releng_tool.api import RelengExtractExtensionInterface
from releng_tool.api import RelengFetchExtensionInterface
from releng_tool.api import RelengInvalidHandlerSignatureException
from releng_tool.api import RelengInvalidSetupException
from releng_tool.api import RelengPackageExtensionInterface
from releng_tool.api import RelengRegistryInterface
from releng_tool.api import RelengVersionNotSupportedException
from releng_tool.defs import ListenerEvent
from releng_tool.support import require_version
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import verbose
from typing import cast
import inspect


#: prefix requirement for extension named types
PREFIX_REQUIREMENT = 'ext-'


class RelengRegistry(RelengRegistryInterface):
    """
    extension registry

    Registry provides a means for external implementation to hook into various
    stages of a release engineering process.

    Attributes:
        extension: list of registered extensions
        extract_types: registered extraction handlers
        fetch_types: registered fetch handlers
        package_types: registered package handlers
    """
    def __init__(
        self,
    ) -> None:
        self.extension: list[str] = []
        self.extract_types: dict[str, RelengExtractExtensionInterface] = {}
        self.fetch_types: dict[str, RelengFetchExtensionInterface] = {}
        self.package_types: dict[str, RelengPackageExtensionInterface] = {}
        self._listeners: dict[str, list[EventListener]] = {}
        self._listener_id = 0
        self._loading_extension: str | None = None

        # always load base/example extension
        self.load('releng_tool.ext.seed')

    def load_all_extensions(
        self,
        names: Sequence[str],
    ) -> bool:
        """
        load all provided extensions into the registry

        Attempts to load all extensions provides in the names collection. If an
        extension which is already loaded in the registry is provided, the
        request to load the specific extension is ignored. If an extension could
        not be loaded, an error is generated and this method will return
        ``False``. This method will continue to load extensions, even if a
        single extension in the collection fails to load.

        Args:
            names: names of the extensions to load

        Returns:
            whether or not all extensions are loaded in the registry
        """
        loaded = True
        for name in names:
            if not self.load(name):
                loaded = False
        return loaded

    def load(
        self,
        name: str,
        *,
        ignore: bool = True,
    ) -> bool:
        """
        load the provided extension into the registry

        Attempts to load an extension with the provided name value. If an
        extension which is already loaded in the registry is provided, the
        request to load the specific extension is ignored. If an extension could
        not be loaded, a warning is generated and this method will return
        ``False``.

        Args:
            name: name of the extension to load
            ignore: ignore if the detected extension could not be loaded

        Returns:
            whether or not the extension was loaded in the registry
        """

        # ignore if extension is already loaded
        if name in self.extension:
            return True

        self._loading_extension = name

        loaded = False
        debug('attempting to load extension: {}', name)
        try:
            plugin = import_module(name)

            if hasattr(plugin, 'releng_setup'):
                if not ignore:
                    plugin.releng_setup(self)
                    loaded = True
                else:
                    try:
                        plugin.releng_setup(self)
                        loaded = True
                    except RelengInvalidSetupException as e:
                        err('extension is not supported '
                            'due to an invalid setup: {}\n'
                            ' ({})', name, e)
                    except RelengVersionNotSupportedException as e:
                        err('extension is not supported '
                            'with this version: {}\n'
                            ' ({})', name, e)

                if loaded:
                    self.extension.append(name)
                    verbose('loaded extension: {}', name)
                    loaded = True
            else:
                err('extension does not have a setup method: {}', name)
        except ModuleNotFoundError:
            err('unable to find extension: {}', name)

        self._loading_extension = None

        return loaded

    def add_extract_type(
        self,
        name: str,
        handler: object,
    ) -> None:
        """
        register extraction support with a given name for this extension

        An extension will invoke this method will attempting to support a custom
        extraction method for a release engineering process. The extraction
        type is identified by the provided ``name`` value. Packages being
        processed with VCS type paired with a extension-defined fetch type or a
        package extraction override will be processed through the provided
        ``handler``.

        An extension must define a proper ``name`` for the extract-type:

         - The name is a string value.
         - The name must be prefixed with ``ext-``.
         - The name should be all lowercase.
         - The dash character ``-`` is the recommended separator.

        The ``handler`` must be compatible with the implementation defined in
        ``RelengExtractExtensionInterface``. There is no requirement that the
        handler needs to inherit this interface.

        Additional notes:

         - The releng-tool process may instantiate one or more of the provided
            handler types.
         - The first extension loaded with a custom extract-type will take
            precedence over other extensions.

        Args:
            name: the name of this extract type
            handler: the extract-type class handler

        Raises:
            RelengInvalidSetupException: raised when the provided ``name`` or
                ``handler`` values are not supported by the releng-tool process
        """

        if not isinstance(name, str):
            raise RelengInvalidSetupException('invalid extract name provided')

        name_key = name.lower()

        if not name_key.startswith(PREFIX_REQUIREMENT):
            raise RelengInvalidSetupException('extension-defined extract types '
                f'must be prefixed with "{PREFIX_REQUIREMENT}"')

        if name_key in self.extract_types:
            raise RelengInvalidSetupException(f'extension extract type {name} '
                'is already defined by another extension')

        if not inspect.isclass(handler):
            raise RelengInvalidSetupException('handler is not a class')

        extract_type = handler()
        extract_op = getattr(extract_type, 'extract', None)

        if not callable(extract_op):
            raise RelengInvalidSetupException('extract type does not defined '
                'required method(s)')

        self.extract_types[name_key] = \
            cast(RelengExtractExtensionInterface, extract_type)

    def add_fetch_type(
        self,
        name: str,
        handler: object,
    ) -> None:
        """
        register fetch support with a given name for this extension

        An extension will invoke this method will attempting to support a custom
        fetch method for a release engineering process. The fetch type is
        identified by the provided ``name`` value. Packages being processed with
        a matching VCS type will be processed through the provided ``handler``.

        An extension must define a proper ``name`` for the fetch-type:

         - The name is a string value.
         - The name must be prefixed with ``ext-``.
         - The name should be all lowercase.
         - The dash character ``-`` is the recommended separator.

        The ``handler`` must be compatible with the implementation defined in
        ``RelengFetchExtensionInterface``. There is no requirement that the
        handler needs to inherit this interface.

        Additional notes:

         - The releng-tool process may instantiate one or more of the provided
            handler types.
         - The first extension loaded with a custom fetch-type will take
            precedence over other extensions.

        Args:
            name: the name of this fetch type
            handler: the fetch-type class handler

        Raises:
            RelengInvalidSetupException: raised when the provided ``name`` or
                ``handler`` values are not supported by the releng-tool process
        """

        if not isinstance(name, str):
            raise RelengInvalidSetupException('invalid fetch name provided')

        name_key = name.lower()

        if not name_key.startswith(PREFIX_REQUIREMENT):
            raise RelengInvalidSetupException('extension-defined fetch types '
                f'must be prefixed with "{PREFIX_REQUIREMENT}"')

        if name_key in self.fetch_types:
            raise RelengInvalidSetupException(f'extension fetch type {name} is '
                'already defined by another extension')

        if not inspect.isclass(handler):
            raise RelengInvalidSetupException('handler is not a class')

        fetch_type = handler()
        fetch_op = getattr(fetch_type, 'fetch', None)

        if not callable(fetch_op):
            raise RelengInvalidSetupException('fetch type does not defined '
                'required method(s)')

        self.fetch_types[name_key] = \
            cast(RelengFetchExtensionInterface, fetch_type)

    def add_package_type(
        self,
        name: str,
        handler: object,
    ) -> None:
        """
        register package support with a given name for this extension

        An extension will invoke this method will attempting to support a custom
        package methods for a release engineering process. The package type is
        identified by the provided ``name`` value. Packages being processed with
        a matching type will be processed through the provided ``handler`` for
        each package stage (configuration, building, etc.).

        An extension must define a proper ``name`` for the package-type:

         - The name is a string value.
         - The name must be prefixed with ``ext-``.
         - The name should be all lowercase.
         - The dash character ``-`` is the recommended separator.

        The ``handler`` must be compatible with the implementation defined in
        ``RelengPackageExtensionInterface``. There is no requirement that the
        handler needs to inherit this interface.

        Additional notes:

         - The releng-tool process may instantiate one or more of the provided
            handler types.
         - The first extension loaded with a custom package-type will take
            precedence over other extensions.

        Args:
            name: the name of this package type
            handler: the package-type class handler

        Raises:
            RelengInvalidSetupException: raised when the provided ``name`` or
                ``handler`` values are not supported by the releng-tool process
        """

        if not isinstance(name, str):
            raise RelengInvalidSetupException('invalid package name provided')

        name_key = name.lower()

        if not name_key.startswith(PREFIX_REQUIREMENT):
            raise RelengInvalidSetupException('extension-defined package types '
                f'must be prefixed with "{PREFIX_REQUIREMENT}"')

        if name_key in self.package_types:
            raise RelengInvalidSetupException(f'extension package type {name} '
                'is already defined by another extension')

        if not inspect.isclass(handler):
            raise RelengInvalidSetupException('handler is not a class')

        package_type = handler()
        build_op = getattr(package_type, 'build', None)
        configure_op = getattr(package_type, 'configure', None)
        install_op = getattr(package_type, 'install', None)

        if (not callable(build_op) or not callable(configure_op) or
                not callable(install_op)):
            raise RelengInvalidSetupException('package type does not defined '
                'required method(s)')

        self.package_types[name_key] = \
            cast(RelengPackageExtensionInterface, package_type)

    def connect(
        self,
        name: str,
        handler: object,
        priority: int = 100,
    ) -> int:
        """
        register a handler for a specific releng-tool event

        For the lifecycle of a releng-tool run, a series of events may be
        triggered. An extension will invoke this method when attempting to
        have a callback triggered when a given event occurs.

        An extension must provide a supported ``name`` for an event type:

         - ``config-loaded``: after a configuration is processed
         - ``package-bootstrap-finished``: after a package bootstrap event
         - ``package-bootstrap-started``: before a package bootstrap event
         - ``package-build-finished``: after a package build event
         - ``package-build-started``: before a package build event
         - ``package-configure-finished``: after a package configure event
         - ``package-configure-started``: before a package configure event
         - ``package-install-finished``: after a package install event
         - ``package-install-started``: before a package install event
         - ``package-postprocess-finished``: after a package post-process event
         - ``package-postprocess-started``: before a package post-process event
         - ``post-build-finished``: after a post-build event ends
         - ``post-build-started``: before a post-build event starts

        The ``handler`` shall be able to accept keyword arguments
        (``**kwargs``). Available keyword arguments will vary based on the
        event type.

         - ``env`` keyword argument, representing the active script
           environment for the given stage of a releng-tool process. An
           extension may attempt to override or inject changes to this
           environment.

        A priority value can be set to order when an extension is notified
        for a given even (over other extensions).

        Args:
            name: the name of the event to listen for
            handler: the event handler
            priority: the priority of the event handler

        Returns:
            the identifier for this connect request

        Raises:
            RelengInvalidSetupException: raised when the provided ``name``,
                ``handler`` or ``priority`` values are not supported by
                the releng-tool process
        """

        if not callable(handler):
            raise RelengInvalidSetupException('handler is not callable')

        if name not in ListenerEvent:
            raise RelengInvalidSetupException(f'invalid event name: {name}')

        elisteners = self._listeners.setdefault(name, [])
        elistener = EventListener(self._loading_extension,
            self._listener_id, handler, priority)
        elisteners.append(elistener)
        self._listener_id += 1
        return elistener.id

    def disconnect(
        self,
        listener_id: int,
    ) -> None:
        """
        unregister an event handler previously configured in releng-tool

        An extension may use ``connect`` to register for specific events that
        can be triggered in releng-tool. This call can be used to unregister
        a previously made registration request.

        Args:
            listener_id: the listener identifier to unregister
        """

        for event_listeners in self._listeners.values():
            for listener in event_listeners:
                if listener.id == listener_id:
                    event_listeners.remove(listener)
                    break

    def emit(
        self,
        name: str,
        **kwargs: object,
    ) -> None:
        """
        emit a releng-tool event

        Invoking this call will notify each extension who has registered
        to listen for the provided event type.

        Args:
            name: the name of the event
            **kwargs: key-value arguments

        Raises:
            RelengInvalidHandlerSignatureException: raised when an event
                handler has an invalid/unsupported signature
        """

        event_listeners = self._listeners.get(name)
        if event_listeners:
            debug('trigger event: {}', name)
            event_listeners.sort(key=lambda x: x.priority)
            for listener in event_listeners:
                sig = signature(listener.handler)
                try:
                    sig.bind(**kwargs)
                except TypeError as e:
                    msg = f'listener on "{name}" ({listener.origin}) '
                    msg += 'has invalid signature'
                    raise RelengInvalidHandlerSignatureException(msg) from e
                else:
                    listener.handler(**kwargs)

    def require_version(
        self,
        version: str,
    ) -> None:
        """
        perform a required-version check

        Enables an extension to explicitly check for a required releng-tool
        version before being loaded. Invoking this method with a
        dotted-separated ``version`` string, the string will be parsed and
        compared with the running releng-tool version. If the required version
        is met, this method will have no effect. In the event that the required
        version is not met, the exception ``RelengVersionNotSupportedException``
        will be raised. The extension implementation does not need to explicitly
        handle this exception (as it is caught by the registry loading process).

        Args:
            version: dotted-separated version string

        Raises:
            RelengVersionNotSupportedException: raised when the required version
                for this extension is not met
        """

        if not require_version(version, quiet=True, critical=False):
            raise RelengVersionNotSupportedException(
                f'requires {version}, has {releng_version}')


class EventListener:
    """
    an event listener

    Attributes:
        id_: identifier for this registered listener
        handler: the handler to invoke
        origin: the origin of this listener
        priority: the priority of this listener
    """
    def __init__(
        self,
        origin: str | None,
        id_: int,
        handler: Callable,
        priority: int,
    ) -> None:
        self.id = id_
        self.handler = handler
        self.origin = origin
        self.priority = priority
