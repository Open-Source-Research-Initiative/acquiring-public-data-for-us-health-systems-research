function result = comparePaRhtPaymentSources(decisionsFile, evidenceFile)
%COMPAREPARHTPAYMENTSOURCES Compare adjudications over the same financial window.
%   Without arguments, reproduce the frozen exploratory December comparison.
%   With two CSV paths, analyze one reviewed observation from the decision
%   worksheet and its evidence register. See analysis/matlab/README.md.

    matlabFolder = fileparts(mfilename('fullpath'));
    root = fileparts(fileparts(matlabFolder));
    data = fullfile(root, 'data', 'pa-rht');
    snapshots = fullfile(data, 'snapshots');
    frozen = readPaRhtCsv(fullfile(snapshots, 'december-2026-scores.csv'));
    assert(height(frozen) == 197 && numel(unique(frozen.project_id)) == height(frozen), ...
        'PA_RHT:Frame', 'The frozen reconciled frame must contain 197 unique project IDs.');
    assert(nargin == 0 || nargin == 2, 'PA_RHT:Inputs', 'Supply both CSV paths or neither.');

    if nargin == 0
        [observation, pairs] = decemberPairs(frozen);
        result.evidenceCutoff = commonValue(frozen.evidence_frozen_at);
        result.decemberDiagnostics = decemberDiagnostics(data, frozen, pairs);
    else
        decisions = readPaRhtCsv(decisionsFile);
        evidence = readPaRhtCsv(evidenceFile);
        [observation, pairs] = reviewedPairs(frozen, decisions, evidence);
        result.financialCutoff = commonValue(decisions.financial_cutoff_date);
        result.evidenceCutoff = commonValue(decisions.evidence_cutoff_at);
    end
    result.observation = observation;
    result.projects = pairs;
    result.coverage = overview(pairs);
    [result.byWindow, result.transitions] = summarizePairs(pairs);
    result.changed = pairs(pairs.status == "compared" & ...
        pairs.report_only ~= pairs.expanded_public, :);
end

function [observation, pairs] = decemberPairs(rows)
    observation = "december_2026_exploratory";
    assert(all(ismember(rows.matched_period_status, ["linked_july_scope", "no_linked_july_scope"])), ...
        'PA_RHT:Scope', 'Unrecognized December scope status.');
    matched = rows.matched_period_status == "linked_july_scope";
    pairs = emptyPairs(rows);
    pairs.status(~matched) = "outside_matched_scope";
    pairs.status(matched) = "compared";
    pairs.scope_id(matched) = "pa_july_return_linked_work";
    pairs.report_edition(matched) = "PA July 31 2026 Year 1 return";
    pairs.period_start(matched) = rows.matched_period_start_date(matched);
    pairs.period_end(matched) = rows.matched_period_end_date(matched);
    pairs.report_only(matched) = rows.matched_report_only_decision(matched);
    pairs.expanded_public(matched) = rows.matched_expanded_public_decision(matched);
    pairs.basis = rows.missing_record;
    assert(all(ismember(pairs.report_only(matched), decisionCodes())) && ...
        all(ismember(pairs.expanded_public(matched), decisionCodes())), ...
        'PA_RHT:Decision', 'Matched December rows require two recorded decisions.');
end

function out = decemberDiagnostics(data, score, pairs)
    matched = pairs.status == "compared";
    windows = unique(pairs(matched, {'period_start', 'period_end'}));
    assert(height(windows) == 1, 'PA_RHT:Window', 'Expected one matched December period.');
    report = readPaRhtCsv(fullfile(data, 'reports', 'use_of_funds.csv'));
    keys = score.july_obligation_ids(matched);
    ids = unique(split(join(keys, "|"), "|"));
    selected = ismember(report.obligation_id, ids);
    assert(nnz(selected) == numel(ids), 'PA_RHT:Locator', 'Missing July obligation rows.');
    reported = str2double(report.disbursed_cents);
    displayed = reported(selected);
    issues = readPaRhtCsv(fullfile(data, 'issuer', 'pennwatch-category-payees.csv'));
    relation = paRhtPeriodRelation(issues.payment_date, issues.payment_date, ...
        windows.period_start, windows.period_end);
    after = relation == "outside" & datetime(issues.payment_date, 'InputFormat', 'yyyy-MM-dd') > ...
        datetime(windows.period_end, 'InputFormat', 'yyyy-MM-dd');
    out = table(nnz(selected), nnz(displayed == 0), nnz(isnan(displayed)), ...
        sum(displayed, 'omitnan'), sum(reported, 'omitnan'), ...
        nnz(relation == "within"), nnz(after), ...
        sum(str2double(issues.displayed_amount_usd(after))), ...
        'VariableNames', {'matched_report_lines', 'explicit_report_zeros', 'blank_report_cells', ...
        'matched_numeric_report_disbursements_cents', 'all_numeric_report_disbursements_cents', ...
        'pennwatch_issues_in_window', 'pennwatch_issues_after_window', ...
        'pennwatch_displayed_usd_after_window'});
end

function [observation, pairs] = reviewedPairs(frozen, rows, evidence)
    assert(height(rows) == height(frozen) && ...
        numel(unique(rows.project_id)) == height(rows) && ...
        all(ismember(rows.project_id, frozen.project_id)), ...
        'PA_RHT:Frame', 'Supply one row per project from the frozen frame.');
    observation = commonValue(rows.observation_id);
    financialCutoff = commonValue(rows.financial_cutoff_date);
    evidenceCutoff = utc(commonValue(rows.evidence_cutoff_at));
    assert(numel(unique(evidence.evidence_id)) == height(evidence) && ...
        all(present(evidence.evidence_id)) && all(ismember(evidence.project_id, rows.project_id)), ...
        'PA_RHT:EvidenceKey', 'Evidence IDs must be distinct and refer to a frame project.');

    pairs = emptyPairs(rows);
    assessability = filled(rows.matched_period_assessability);
    assert(all(ismember(assessability, ["", "assessable", "not_assessable"])), ...
        'PA_RHT:Scope', 'Unrecognized matched period assessability.');
    scoped = assessability == "assessable";
    outside = assessability == "not_assessable";
    pairs.status(outside) = "outside_matched_scope";
    pairs.status(scoped) = "awaiting_pair";
    pairs.basis = rows.missing_link_or_access_gap;
    finalized = filled(rows.review_status) == "finalized";
    assert(~any(finalized & assessability == ""), 'PA_RHT:Scope', ...
        'Finalized rows must record matched period assessability.');
    assert(~any(outside & (present(rows.matched_report_only_decision) | ...
        present(rows.matched_expanded_public_decision))), 'PA_RHT:Scope', ...
        'Unassessable projects cannot contribute paired decisions.');
    if any(scoped)
        pairs.scope_id(scoped) = rows.matched_scope_id(scoped);
        pairs.report_edition(scoped) = rows.matched_report_edition(scoped);
        pairs.period_start(scoped) = rows.matched_period_start_date(scoped);
        pairs.period_end(scoped) = rows.matched_period_end_date(scoped);
        assert(all(present(pairs.scope_id(scoped)) & present(pairs.report_edition(scoped))), ...
            'PA_RHT:Scope', 'Assessable projects require a scope ID and report edition.');
        assert(all(paRhtPeriodRelation(pairs.period_end(scoped), pairs.period_end(scoped), ...
            pairs.period_start(scoped), financialCutoff) == "within"), ...
            'PA_RHT:Window', 'The matched window must end by the observation cutoff.');
        declared = unique(pairs(scoped, {'scope_id', 'report_edition', 'period_start', 'period_end'}));
        assert(numel(unique(declared.scope_id)) == height(declared), 'PA_RHT:Scope', ...
            'A scope ID must refer to one declared window and edition.');
    end

    for i = find(scoped & finalized)'
        row = rows(i, :);
        pair = pairs(i, :);
        a = row.matched_report_only_decision;
        b = row.matched_expanded_public_decision;
        assert(ismember(a, decisionCodes()) && ismember(b, decisionCodes()), ...
            'PA_RHT:Decision', 'A finalized pair requires two dispositions for %s.', row.project_id);
        reportSaved = utc(row.matched_report_only_saved_at);
        expandedSaved = utc(row.matched_expanded_saved_at);
        assert(reportSaved <= expandedSaved, 'PA_RHT:Order', ...
            'Save the report-only decision first for %s.', row.project_id);
        assert(present(row.reviewer_id), 'PA_RHT:Review', 'Missing reviewer for %s.', row.project_id);
        if a ~= "unresolved" || b ~= "unresolved"
            assert(present(row.independent_review_reference), 'PA_RHT:Review', ...
                'A conclusive decision requires an independent review reference for %s.', row.project_id);
        end
        checkEvidence(evidence, row.matched_report_only_evidence_ids, pair, a, ...
            true, min(evidenceCutoff, reportSaved), false);
        checkEvidence(evidence, row.matched_expanded_evidence_ids, pair, b, ...
            false, min(evidenceCutoff, expandedSaved), a ~= b);
        if a ~= b
            assert(present(pair.basis), 'PA_RHT:Change', ...
                'Record the reason for the changed decision for %s.', row.project_id);
        end
        pairs.status(i) = "compared";
        pairs.report_only(i) = a;
        pairs.expanded_public(i) = b;
        pairs.report_only_evidence_ids(i) = row.matched_report_only_evidence_ids;
        pairs.expanded_evidence_ids(i) = row.matched_expanded_evidence_ids;
    end
end

function checkEvidence(evidence, rawIDs, pair, decision, reportOnly, cutoff, changed)
    if present(rawIDs)
        ids = strip(split(rawIDs, "|"));
        [located, ix] = ismember(ids, evidence.evidence_id);
        assert(all(located) && numel(unique(ids)) == numel(ids), ...
            'PA_RHT:EvidenceCitation', 'Invalid citation list for %s.', pair.project_id);
        cited = evidence(ix, :);
    else
        cited = evidence([], :);
    end
    assert(all(cited.project_id == pair.project_id), 'PA_RHT:EvidenceCitation', ...
        'A citation belongs to another project in %s.', pair.project_id);
    if reportOnly
        assert(all(cited.source_set == "program_report"), 'PA_RHT:SourceSet', ...
            'The report-only decision cites supplemental material for %s.', pair.project_id);
    end
    if decision == "unresolved" && ~changed
        return
    end
    available = filled(cited.access_status) == "public" & ...
        ismember(filled(cited.source_set), ["program_report", "supplemental_public"]) & ...
        startsWith(filled(cited.public_url), ["https://", "http://"]) & ...
        present(cited.source_locator) & present(cited.source_edition_or_hash) & ...
        present(cited.origin_lineage_id) & present(cited.first_captured_at);
    supporting = cited(available, :);
    if decision ~= "unresolved"
        % The support code records a reviewer's documentary judgment.
        assert(any(strcmp('payment_support', cited.Properties.VariableNames)), ...
            'PA_RHT:EvidenceSchema', 'Add the payment_support field to the evidence register.');
        support = "qualifying_positive";
        if decision == "affirmatively_absent"
            support = "all_routes_absent";
        end
        supporting = supporting(filled(supporting.payment_support) == support, :);
    end
    eligible = false(height(supporting), 1);
    for i = 1:height(supporting)
        item = supporting(i, :);
        if ~publicBy(item, cutoff)
            continue
        end
        if decision == "unresolved"
            eligible(i) = true;
            continue
        end
        if decision == "verified_positive"
            share = item.documented_project_share_usd_cents;
            hasPositiveShare = ~present(share) || ...
                (~isempty(regexp(char(share), '^[1-9][0-9]*$', 'once')) && ...
                str2double(share) < flintmax);
            eligible(i) = present(item.transfer_id) && present(item.payer) && ...
                present(item.payee) && present(item.transfer_stage) && ...
                present(item.transfer_status) && present(item.named_work_link_or_gap) && hasPositiveShare && ...
                paRhtPeriodRelation(item.event_earliest_date, item.event_latest_date, ...
                pair.period_start, pair.period_end) == "within";
        elseif present(item.coverage_start_date) && present(item.coverage_end_date)
            eligible(i) = paRhtPeriodRelation(pair.period_start, pair.period_end, ...
                item.coverage_start_date, item.coverage_end_date) == "within";
        end
    end
    assert(any(eligible), 'PA_RHT:EvidenceSupport', ...
        'No eligible public support for %s (%s) in the matched period.', pair.project_id, decision);
end

function eligible = publicBy(item, cutoff)
    captured = utc(item.first_captured_at);
    release = item.first_public_at_or_date;
    published = true;
    if present(release)
        if strlength(release) == 10
            localCapture = captured;
            localCapture.TimeZone = 'America/New_York';
            localCapture.Format = 'yyyy-MM-dd';
            published = paRhtPeriodRelation(release, release, "1900-01-01", ...
                string(localCapture)) == "within";
        else
            published = utc(release) <= captured;
        end
    end
    eligible = published && captured <= cutoff;
end

function pairs = emptyPairs(rows)
    n = height(rows);
    pairs = rows(:, {'project_id', 'recipient_label', 'work_label', 'funding_route'});
    pairs.status = repmat("scope_pending", n, 1);
    for name = ["scope_id", "report_edition", "period_start", "period_end", "report_only", ...
            "expanded_public", "basis", "report_only_evidence_ids", "expanded_evidence_ids"]
        pairs.(name) = strings(n, 1);
    end
end

function out = overview(rows)
    labels = ["compared"; "awaiting_pair"; "outside_matched_scope"; "scope_pending"];
    count = sum(rows.status == labels', 1)';
    out = table(labels, count, 'VariableNames', {'status', 'project_count'});
end

function [summary, transitions] = summarizePairs(pairs)
    named = {'scope_id', 'report_edition', 'period_start', 'period_end'};
    scoped = pairs.status == "compared" | pairs.status == "awaiting_pair";
    summary = unique(pairs(scoped, named));
    codes = decisionCodes();
    for label = ["declared_projects", "compared_projects", "pending_projects", "newly_verified", ...
            "verification_removed", "net_change", "unchanged"]
        summary.(label) = zeros(height(summary), 1);
    end
    for code = codes
        summary.("report_" + code) = zeros(height(summary), 1);
        summary.("expanded_" + code) = zeros(height(summary), 1);
    end
    [beforeIndex, afterIndex] = ndgrid(1:numel(codes));
    before = codes(beforeIndex);
    after = codes(afterIndex);
    n = numel(before);
    transitions = summary(repelem((1:height(summary))', n), named);
    transitions.report_only = repmat(before(:), height(summary), 1);
    transitions.expanded_public = repmat(after(:), height(summary), 1);
    transitions.project_count = zeros(height(transitions), 1);
    for j = 1:height(summary)
        scope = scoped & pairs.scope_id == summary.scope_id(j);
        a = pairs.report_only(scope & pairs.status == "compared");
        b = pairs.expanded_public(scope & pairs.status == "compared");
        summary.declared_projects(j) = nnz(scope);
        summary.compared_projects(j) = numel(a);
        summary.pending_projects(j) = nnz(scope) - numel(a);
        summary.newly_verified(j) = nnz(a ~= "verified_positive" & b == "verified_positive");
        summary.verification_removed(j) = nnz(a == "verified_positive" & b ~= "verified_positive");
        summary.net_change(j) = summary.newly_verified(j) - summary.verification_removed(j);
        summary.unchanged(j) = nnz(a == b);
        for code = codes
            summary.("report_" + code)(j) = nnz(a == code);
            summary.("expanded_" + code)(j) = nnz(b == code);
        end
        ix = (j-1)*n + (1:n);
        transitions.project_count(ix) = sum(a == before(:)' & b == after(:)', 1)';
    end
end

function codes = decisionCodes()
    codes = ["verified_positive", "affirmatively_absent", "unresolved"];
end

function flag = present(values)
    flag = ~ismissing(values) & strlength(strip(values)) > 0;
end

function out = filled(values)
    out = values;
    out(ismissing(out)) = "";
end

function out = commonValue(values)
    assert(~isempty(values) && all(present(values)) && numel(unique(values)) == 1, ...
        'PA_RHT:Observation', 'Use one observation and one set of cutoffs per comparison.');
    out = values(1);
end

function time = utc(value)
    assert(present(value), 'PA_RHT:Timestamp', 'Missing timestamp with UTC offset.');
    schema = '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,9})?(Z|[+-]\d{2}:\d{2})$';
    assert(~isempty(regexp(char(value), schema, 'once')), 'PA_RHT:Timestamp', ...
        'Use an ISO 8601 timestamp with seconds and an explicit UTC offset.');
    whole = extractBefore(value, 20);
    zone = string(regexp(char(value), '(Z|[+-]\d{2}:\d{2})$', 'match', 'once'));
    time = datetime(whole + zone, 'InputFormat', "yyyy-MM-dd'T'HH:mm:ssXXX", 'TimeZone', 'UTC');
    fraction = regexp(char(value), '\.\d+', 'match', 'once');
    if ~isempty(fraction)
        time = time + seconds(str2double("0" + fraction));
    end
end
