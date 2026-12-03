# -*- coding: utf-8 -*-
"""Fold the marketing person's E-account into her A034-E-... account.

Decision of 03.12.2026: E-KD003-KDOLEGA goes, A034-E-KD003-KDOLEGA stays -
one account per person, as for A038, A012 and A056. Everything that points
at the E-account (her payroll lines, the employee) is repointed in SQL by
the repair's own helper, then the E-account is deleted. Payroll synced
later finds the A034-E account by code (sync_hub _own_employee_account_ids)
once no E-account with that code is left.

Repeatable: with the E-account gone there is nothing left to do.
"""
import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

MERGES = (('E-KD003-KDOLEGA', 'A034-E-KD003-KDOLEGA'),)


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    Account = env['account.analytic.account'].with_context(active_test=False)
    repair = env['mj.rcp.repair']
    references = None
    for source_code, target_code in MERGES:
        source = Account.search([('code', '=', source_code)])
        target = Account.search([('code', '=', target_code)])
        if not source:
            _logger.info("mj_rcp_repair: %s already merged", source_code)
            continue
        if len(source) != 1 or len(target) != 1:
            _logger.warning("mj_rcp_repair: %s -> %s left alone: %d source / %d target "
                            "accounts with this code", source_code, target_code,
                            len(source), len(target))
            continue
        if references is None:
            references = repair._account_references()
        moved = repair._move_account_references(target, source, references)
        if not target.active:
            target.write({'active': True})
        source.unlink()
        _logger.info("mj_rcp_repair: %s <- %s (deleted) %s", target_code, source_code,
                     ', '.join('%s %d' % item for item in sorted(moved.items())))
