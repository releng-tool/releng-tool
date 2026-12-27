# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.api import RelengBuildOptions
from releng_tool.api import RelengConfigureOptions
from releng_tool.api import RelengExtractOptions
from releng_tool.api import RelengFetchOptions
from releng_tool.api import RelengInstallOptions
from releng_tool.api import RelengRegistryInterface
from releng_tool.util.log import log


def releng_setup(
    app: RelengRegistryInterface,
) -> None:
    seed_ext_type = RelengSeedExtension
    app.add_fetch_type('ext-seed', seed_ext_type)
    app.add_extract_type('ext-seed', seed_ext_type)
    app.add_package_type('ext-seed', seed_ext_type)


class RelengSeedExtension:
    def fetch(
        self,
        name: str,
        opts: RelengFetchOptions,
    ) -> Path | None:
        log('(seed) package', opts.name, 'has been fetched')

        try:
            with open(opts.cache_file, 'w'):
                pass
        except OSError:
            return None
        else:
            return opts.cache_file

    def extract(
        self,
        name: str,
        opts: RelengExtractOptions,
    ) -> bool:
        log('(seed) package', opts.name, 'has been extracted')
        return True

    def configure(
        self,
        name: str,
        opts: RelengConfigureOptions,
    ) -> bool:
        log('(seed) package', opts.name, 'has been configured')
        return True

    def build(
        self,
        name: str,
        opts: RelengBuildOptions,
    ) -> bool:
        log('(seed) package', opts.name, 'has been built')
        return True

    def install(
        self,
        name: str,
        opts: RelengInstallOptions,
    ) -> bool:
        log('(seed) package', opts.name, 'has been installed')
        return True
