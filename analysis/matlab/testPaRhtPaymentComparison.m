function testPaRhtPaymentComparison()
%TESTPARHTPAYMENTCOMPARISON Check the archived result and simulated follow-up reviews.

    baseline = comparePaRhtPaymentSources();
    w = baseline.byWindow;
    assert(height(w) == 1 && w.compared_projects == 100 && ...
        w.report_unresolved == 100 && w.expanded_unresolved == 100 && ...
        w.newly_verified == 0 && w.verification_removed == 0);
    assert(baseline.coverage.project_count(baseline.coverage.status == "outside_matched_scope") == 97);
    d = baseline.decemberDiagnostics;
    assert(d.matched_report_lines == 127 && d.explicit_report_zeros == 127 && ...
        d.pennwatch_issues_in_window == 0 && d.pennwatch_issues_after_window == 46 && ...
        d.pennwatch_displayed_usd_after_window == 25250186);
    assert(height(checkPaRhtPaymentRules()) == 15);
    assert(paRhtPeriodRelation("", "2026-09-02", "2026-08-01", "2026-10-30") == "indeterminate");
    assert(paRhtPeriodRelation("2027-01-20", "2027-01-30", ...
        "2026-10-31", "2027-01-24") == "indeterminate");

    here = fileparts(mfilename('fullpath'));
    root = fileparts(fileparts(here));
    input = fullfile(root, 'data', 'pa-rht', 'snapshots');
    rows = readPaRhtCsv(fullfile(input, 'january-2027-decisions.csv'));
    empty = readPaRhtCsv(fullfile(input, 'january-2027-evidence.csv'));
    pending = comparePaRhtPaymentSources(fullfile(input, 'january-2027-decisions.csv'), ...
        fullfile(input, 'january-2027-evidence.csv'));
    assert(isempty(pending.byWindow) && ...
        pending.coverage.project_count(pending.coverage.status == "scope_pending") == 197);

    % Synthetic records verify the workflow. They are never saved as study data.
    folder = tempname;
    mkdir(folder);
    cleanup = onCleanup(@() rmdir(folder, 's'));
    paths = {fullfile(folder, 'decisions.csv'), fullfile(folder, 'evidence.csv')};
    n = height(rows);
    rows.matched_scope_id = strings(n, 1);
    rows.matched_report_edition = strings(n, 1);
    scoped = 1:3;
    pair = 1:2;
    rows.matched_scope_id(scoped) = "synthetic_october";
    rows.matched_report_edition(scoped) = "TEST";
    rows.matched_period_assessability(scoped) = "assessable";
    rows.matched_period_start_date(scoped) = "2025-12-29";
    rows.matched_period_end_date(scoped) = "2026-10-30";
    rows.review_status(pair) = "finalized";
    rows.reviewer_id(pair) = "synthetic-reviewer";
    rows.independent_review_reference(pair) = "synthetic-independent-review";
    rows.matched_report_only_saved_at(pair) = "2027-01-29T14:00:00-05:00";
    rows.matched_expanded_saved_at(pair) = "2027-01-29T14:15:00-05:00";
    rows.missing_link_or_access_gap(pair) = ["Issuer evidence adds verification"; "Correction voids apparent issue"];
    rows.matched_report_only_decision(pair) = ["unresolved"; "verified_positive"];
    rows.matched_expanded_public_decision(pair) = ["verified_positive"; "unresolved"];
    rows.matched_report_only_evidence_ids(2) = "E2";
    rows.matched_expanded_evidence_ids(pair) = ["E1"; "E2|E3"];
    evidence = table('Size',[3 width(empty)], ...
        'VariableTypes',repmat({'string'},1,width(empty)), ...
        'VariableNames',empty.Properties.VariableNames);
    evidence.evidence_id = ["E1"; "E2"; "E3"];
    evidence.project_id = rows.project_id([1; 2; 2]);
    evidence.source_set = ["supplemental_public"; "program_report"; "supplemental_public"];
    evidence.access_status(:) = "public";
    evidence.public_url(:) = "https://example.org/synthetic";
    evidence.source_locator(:) = "synthetic row";
    evidence.source_edition_or_hash(:) = "TEST";
    evidence.origin_lineage_id = evidence.evidence_id;
    evidence.first_captured_at(:) = "2027-01-29T12:00:00-05:00";
    evidence.first_public_at_or_date(:) = "2027-01-29";
    evidence.event_earliest_date(:) = "2026-10-30";
    evidence.event_latest_date(:) = "2026-10-30";
    evidence.transfer_id = ["T1"; "T2"; "T2"];
    evidence.payer(:) = "synthetic payer";
    evidence.payee(:) = "synthetic payee";
    evidence.transfer_stage(:) = "state_to_recipient";
    evidence.transfer_status = ["paid"; "paid"; "void"];
    evidence.named_work_link_or_gap(:) = "synthetic scope record";
    evidence.payment_support = ["qualifying_positive"; "qualifying_positive"; "context_only"];

    writetable(rows, paths{1});
    writetable(evidence, paths{2});
    paired = comparePaRhtPaymentSources(paths{:});
    w = paired.byWindow;
    assert(w.declared_projects == 3 && w.compared_projects == 2 && w.pending_projects == 1);
    assert(w.newly_verified == 1 && w.verification_removed == 1 && w.net_change == 0);
    assert(sum(paired.transitions.project_count) == 2 && height(paired.changed) == 2);

    bad = evidence;
    bad.event_latest_date(1) = "2026-10-31";
    reject(bad, paths, 'PA_RHT:EvidenceSupport');
    bad = evidence;
    bad.access_status(1) = "request_only";
    reject(bad, paths, 'PA_RHT:EvidenceSupport');
    bad = evidence;
    bad.first_captured_at(1) = "2027-01-29T22:00:00.001Z";
    reject(bad, paths, 'PA_RHT:EvidenceSupport');
    bad = evidence;
    bad.documented_project_share_usd_cents(1) = "0";
    reject(bad, paths, 'PA_RHT:EvidenceSupport');
    bad = evidence;
    bad.source_set(2) = "supplemental_public";
    reject(bad, paths, 'PA_RHT:SourceSet');
    fprintf('PASS the December comparison, four-state controls and simulated follow-up decisions.\n');
end

function reject(evidence, paths, errorId)
    writetable(evidence, paths{2});
    try
        comparePaRhtPaymentSources(paths{:});
    catch problem
        assert(strcmp(problem.identifier, errorId), ...
            'PA_RHT:Test', 'Expected %s but received %s.', errorId, problem.identifier);
        return
    end
    error('PA_RHT:Test', 'Expected comparison rejection %s.', errorId);
end
