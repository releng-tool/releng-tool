# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests import RelengToolTestCase
from tests import newprjcfg
from tests import prepare_testenv
from tests import setpkgcfg
from tests import setprjcfg
from tests import writepkgcfg
from tests import writeprjcfg


class TestDefaultEngineBase(RelengToolTestCase):
    """
    a default engine setup unit test base

    Provides a base class for unit tests that want a releng-tool engine setup
    using a default/minimal configuration. This class avoids the need for
    projects to manually prepare a engine/template and use calls `setpkgcfg`
    and `setprjcfg` to make tweaks before starting an engine.

    Attributes:
        engine: the prepared engine
    """

    def run(self, result=None):
        """
        run the test

        Run the test, collecting the result into the TestResult object passed as
        result. See `unittest.TestCase.run()` for more details.

        Args:
            result (optional): the test result to populate
        """

        with self.env_wrap(), self.syspath_wrap():
            with prepare_testenv(
                    config=self.default_config(),
                    template=self.default_template(),
            ) as engine:
                self.engine = engine
                super().run(result)

    def default_config(self) -> dict[str, object] | None:
        """
        the default configuration to use

        Returns the configuration to be used when preparing a test environment
        for a unit test. This call is to be overridden by implementations
        using TestDefaultEngineBase.

        Returns:
            the configuration; `None` if there are no configuration overrides
        """
        return None

    def default_template(self) -> str | None:
        """
        the default template to use

        Returns the template to be used when preparing a test environment
        for a unit test. This call is to be overridden by implementations
        using TestDefaultEngineBase.

        Returns:
            the template (defaults of `minimal`)
        """
        return 'minimal'

    # helpers

    def newprjcfg(self, value: str) -> None:
        newprjcfg(self.engine, value)

    def setpkgcfg(self, pkg_name: str, key: str, value: object) -> None:
        setpkgcfg(self.engine, pkg_name, key, value)

    def setprjcfg(self, key: str, value: object) -> None:
        setprjcfg(self.engine, key, value)

    def writepkgcfg(self, pkg_name: str, value: str) -> None:
        writepkgcfg(self.engine, pkg_name, value)

    def writeprjcfg(self, value: str) -> None:
        writeprjcfg(self.engine, value)
