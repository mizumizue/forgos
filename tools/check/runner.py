from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from .checks.done_vs_draft import check_done_vs_draft
from .checks.front_matter import check_front_matter
from .checks.no_impl_refs import check_no_impl_refs
from .checks.promote_aftermath import check_promote_aftermath
from .checks.quality_catalog import check_quality_catalog
from .checks.quality_gates import (
    check_quality_hard_gate,
    check_quality_related_specs,
    check_spec_quality_coverage,
)
from .checks.spec_test_coverage import (
    check_quality_test_coverage,
    check_spec_test_coverage,
)
from .models import CheckResult, Failure


def run_checks(
    root: Path,
    *,
    promoted_slugs: Sequence[str] = (),
    skip_spec_tests: bool = False,
) -> CheckResult:
    root = root.resolve()
    failures: list[Failure] = []
    failures.extend(check_no_impl_refs(root))
    failures.extend(check_front_matter(root))
    failures.extend(check_done_vs_draft(root))
    failures.extend(check_promote_aftermath(root, promoted_slugs))
    failures.extend(check_quality_catalog(root))
    failures.extend(check_quality_hard_gate(root))
    failures.extend(check_quality_related_specs(root))
    if not skip_spec_tests:
        failures.extend(check_spec_test_coverage(root))
        failures.extend(check_quality_test_coverage(root))
        failures.extend(check_spec_quality_coverage(root))
    return CheckResult(failures=tuple(failures))
