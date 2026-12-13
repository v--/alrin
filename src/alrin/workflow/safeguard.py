import logging
import os
import subprocess

import click

from alrin.logging import inject_subject
from alrin.source import AlrinPackageSource


logger = logging.getLogger(__name__)


def print_with_pager(text: str) -> None:
    pager = os.environ.get('ALRIN_PAGER', os.environ.get('PAGER', 'less'))
    subprocess.run(pager, input=text.encode('utf-8'), shell=True, check=True)


def confirm_new_package(pkg: AlrinPackageSource, noconfirm: bool) -> bool:
    # We want an exception to be raised here if the PKGBUILD file cannot be read.
    pkgbuild = pkg.read_pkgbuild()

    if not noconfirm and click.confirm('View PKGBUILD?', default=True):
        print_with_pager(pkgbuild)

    return noconfirm or click.confirm('Perform build?', default=True)


def confirm_update(pkg: AlrinPackageSource, noconfirm: bool) -> bool:
    diff = pkg.repo.diff(pkg.viat_meta.git_ref)

    if diff.patch:
        if not noconfirm and click.confirm('View diff?', default=True):
            print_with_pager(diff.patch)
    else:
        with inject_subject(logger, pkg.pkgbase):
            logger.info('No diff to view')

    return noconfirm or click.confirm('Perform build?', default=True)
