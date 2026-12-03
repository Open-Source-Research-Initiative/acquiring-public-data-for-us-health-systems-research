function results = runPaRhtPaperReplications()
%RUNPARHTPAPERREPLICATIONS Recompute selected comparator-paper results.
%   Run from the repository or from the standalone download with
%   addpath('analysis/matlab'); results = runPaRhtPaperReplications();
%   Inputs are local CSVs. This function uses base MATLAB and returns tables.

    matlabFolder = fileparts(mfilename('fullpath'));
    repositoryRoot = fileparts(fileparts(matlabFolder));
    inputs = fullfile(repositoryRoot, 'data', 'pa-rht', 'replication');
    read = @(file) readtable(fullfile(inputs, file), 'TextType', 'string');
    results.lindenfeld = checkDisclosure(read('lindenfeld-appendix.csv'));
    results.kavanaugh = checkCapture(read('kavanaugh-table1.csv'));
    results.li = checkSettlementShares(read('li-table2b-comparison.csv'));
    results.foxDisclosure = checkFactSheets(read('fox-fact-sheets.csv'));
    results.foxObjectives = tabulateObjectives(read('fox-disbursements.csv'));
    results.foxFY21Sectors = tabulateSectors(read('fox-fy21-sectors.csv'));
    results.foxCorrelations = checkCorrelations(read('fox-localization.csv'));
    paymentFile = fullfile(inputs, 'rht-payment-examples.csv');
    paymentOptions = detectImportOptions(paymentFile, 'TextType', 'string');
    paymentOptions = setvartype(paymentOptions, 'transaction', 'string');
    results.rhtExamples = comparePaymentFields(readtable(paymentFile, paymentOptions));
    results.paPaymentLeads = checkPennwatchLeads(read('pa-pennwatch-amount-leads.csv'));
end

function result = checkDisclosure(rows)
    criteria = ["interest", "other_use_separate", "named_activity", ...
        "sub_county", "entity_report", "state_tracker", "recent_period"];
    scores = rows{:, cellstr(criteria)};
    assert(height(rows) == 21 && numel(unique(rows.state)) == 21 && ...
        all(ismember(scores(:), [0 1])), 'Invalid appendix ratings.');
    flagged = rows.local_report_unavailable == 1;
    expected = [5; 17; 12; 17; 17; 12; 16];
    counts = sum(scores, 1)';
    assert(isequal(counts, expected) && nnz(flagged) == 2, ...
        'Appendix counts differ from the recorded transcription.');
    availableCounts = sum(scores(~flagged, :), 1)';
    result = table(criteria', counts, 100 * counts / height(rows), ...
        availableCounts, 100 * availableCounts / nnz(~flagged), ...
        'VariableNames', {'criterion', 'count_all', 'percent_all', ...
        'count_when_reports_available', 'percent_when_reports_available'});
end

function result = checkCapture(rows)
    assert(height(rows) == 13 && numel(unique(rows.state)) == 13 && ...
        all(rows.published_capture_pct > 0), 'Invalid capture Table 1.');
    capture = sum(rows.estimated_capture_cents);
    total = 12095000000; % Reported regional actual-expenditure total in cents.
    westVirginia = rows.state == "West Virginia";
    % The WV denominator is implied by its rounded published rate and amount.
    wvCash = rows.estimated_capture_cents(westVirginia) / ...
        (rows.published_capture_pct(westVirginia) / 100);
    withoutWV = capture - rows.estimated_capture_cents(westVirginia);
    regional = 100 * capture / total;
    excludingWV = 100 * withoutWV / (total - wvCash);
    assert(capture == 1016000000 && round(regional, 1) == 8.4 && ...
        round(excludingWV, 1) == 6.4, 'Capture aggregates did not reproduce.');
    result = table(["region"; "region_excluding_WV"], ...
        [capture; withoutWV], [total; total - wvCash], ...
        [regional; excludingWV], [8.4; 6.4], ...
        'VariableNames', {'scope', 'estimated_capture_cents', ...
        'denominator_approx_cents', 'calculated_pct', 'published_pct'});
end

function result = checkSettlementShares(rows)
    assert(height(rows) == 6 && numel(unique(rows.state)) == 6 && ...
        all(rows.reported_trackable_cents > 0 & rows.reported_received_cents > 0), ...
        'Invalid Table 2b state totals.');
    result = rows;
    result.harm_calculated_pct = 100 * rows.reported_harm_cents ./ ...
        rows.reported_trackable_cents;
    result.treatment_calculated_pct = 100 * rows.reported_treatment_cents ./ ...
        rows.reported_trackable_cents;
    assert(all(round(result.harm_calculated_pct, 2) == rows.reported_harm_pct) && ...
        all(round(result.treatment_calculated_pct, 2) == rows.reported_treatment_pct), ...
        'Reported Table 2b percentages did not reproduce.');
    result.spent_or_committed_share_of_receipts_pct = 100 * ...
        rows.reported_trackable_cents ./ rows.reported_received_cents;
    result.report_minus_public_chart_cents = ...
        rows.reported_trackable_cents - rows.kff_chart_category_cents;
    % Published denominators have one decimal place in USD.
    result.agrees_at_published_precision = abs(result.report_minus_public_chart_cents) <= 5;
end

function result = checkFactSheets(rows)
    assert(height(rows) == 45 && numel(unique(rows.project)) == 45, ...
        'Invalid project fact-sheet frame.');
    fields = ["prime_named", "total_budget", "partial_funding", "email_contact", ...
        "award_search", "subaward_listed", "evaluation_available", "spanish_fact_sheet"];
    values = rows{:, cellstr(fields)};
    applicable = ~ismissing(values) & values ~= "N/A";
    strict = sum(values == "Yes", 1)';
    withQualified = sum(ismember(values, ["Yes", "Yes*"]), 1)';
    assert(strict(2) == 7 && strict(8) == 36, 'Fact-sheet counts differ.');
    result = table(fields', sum(applicable, 1)', strict, withQualified, ...
        100 * withQualified / height(rows), ...
        'VariableNames', {'criterion', 'applicable_count', 'literal_yes', ...
        'yes_including_qualified', 'percent_including_qualified_all_projects'});
end

function result = tabulateObjectives(rows)
    assert(height(rows) == 2905 && numel(unique(rows.source_row)) == height(rows), ...
        'Invalid ForeignAssistance.gov archived rows.');
    rows = rows(rows.fiscal_year >= 2012 & rows.fiscal_year <= 2022, :);
    [byYear, year, objective] = findgroups(rows.fiscal_year, rows.objective);
    cents = splitapply(@sum, rows.nominal_cents, byYear);
    [yearGroup, years] = findgroups(rows.fiscal_year);
    yearTotal = splitapply(@sum, rows.nominal_cents, yearGroup);
    [~, yearRow] = ismember(year, years);
    percent = 100 * cents ./ yearTotal(yearRow);
    annual = table(string(year), objective, cents, percent, ...
        'VariableNames', {'period', 'objective', 'net_nominal_cents', 'percent'});
    [byObjective, objectives] = findgroups(rows.objective);
    allYears = splitapply(@sum, rows.nominal_cents, byObjective);
    combined = table(repmat("2012-2022", numel(objectives), 1), objectives, ...
        allYears, 100 * allYears / sum(allYears), ...
        'VariableNames', annual.Properties.VariableNames);
    result = [annual; combined];
    key = result.period == "2022" & result.objective == "Humanitarian";
    assert(height(result) == 84 && round(result.percent(key), 1) == 45.1, ...
        'Objective grouping did not reproduce.');
end

function result = tabulateSectors(rows)
    assert(height(rows) == 952 && numel(unique(rows.source_row)) == height(rows), ...
        'Invalid FY2021 archived rows.');
    [group, sector] = findgroups(rows.sector);
    net = splitapply(@sum, rows.nominal_cents, group);
    result = table(sector, net, 100 * net / sum(net), ...
        'VariableNames', {'sector', 'net_nominal_cents', 'percent'});
end

function result = checkCorrelations(rows)
    values = rows{:, {'localization_2021', 'localization_2022', 'ccsi_2021', 'ccsi_2022'}};
    complete = isfinite(values(:, 1:2)) & isfinite(values(:, 3:4));
    count = sum(complete, 1)';
    r2021 = corrcoef(values(complete(:, 1), 1), values(complete(:, 1), 3));
    r2022 = corrcoef(values(complete(:, 2), 2), values(complete(:, 2), 4));
    correlations = [r2021(1, 2); r2022(1, 2)];
    assert(all(count == 96) && isequal(round(correlations, 3), [0.243; 0.255]), ...
        'Archived localization correlations differ from reported values.');
    result = table([2021; 2022], count, correlations, ...
        'VariableNames', {'year', 'complete_pairs', 'pearson_r'});
end

function result = comparePaymentFields(rows)
    assert(all(rows.amount_cents > 0) && all(rows.transaction ~= ""), ...
        'Invalid payment example data.');
    inScope = rows.in_rht_scope == 1;
    named = rows.named_within_payment == 1;
    assert(all(inScope(named)) && ~any(ismissing(rows.project(named))), ...
        'Named-work flag requires an in-scope project description.');
    oklahoma = rows.state == "OK" & inScope;
    bundledCheck = rows.state == "DE" & rows.transaction == "0000802130";
    selected = [nnz(oklahoma); nnz(bundledCheck)];
    namedCount = [nnz(oklahoma & named); nnz(bundledCheck & named)];
    displayed = [sum(rows.amount_cents(oklahoma)); sum(rows.amount_cents(bundledCheck))];
    namedAmount = [sum(rows.amount_cents(oklahoma & named)); ...
        sum(rows.amount_cents(bundledCheck & named))];
    result = table(["OK_RHT_department_class"; "DE_La_Red_check"], ...
        selected, namedCount, displayed, namedAmount, displayed - namedAmount, ...
        100 * namedAmount ./ displayed, ...
        'VariableNames', {'scope', 'displayed_lines', 'named_RHT_lines', ...
        'displayed_cents', 'named_RHT_cents', 'remaining_cents', 'percent_named_RHT'});
end

function result = checkPennwatchLeads(rows)
    assert(height(rows) == 46 && numel(unique(rows.source_locator)) == height(rows), ...
        'Invalid PennWATCH review extract.');
    assert(all(ismember(rows.verified_project_allocation, [0, 1])) && ...
        all(rows.displayed_cents > 0), 'Invalid payment amounts or decision flags.');
    exact = rows.nearest_award_gap_cents == 0;
    withinOneDollar = abs(rows.nearest_award_gap_cents) <= 100;
    verified = rows.verified_project_allocation == 1;
    count = [height(rows); nnz(exact); nnz(withinOneDollar); nnz(verified)];
    cents = [sum(rows.displayed_cents); sum(rows.displayed_cents(exact)); ...
        sum(rows.displayed_cents(withinOneDollar)); sum(rows.displayed_cents(verified))];
    result = table(["reviewed_issue"; "award_exact"; "award_within_one_dollar"; ...
        "verified_project_allocation"], count, cents, ...
        'VariableNames', {'condition', 'issue_count', 'displayed_cents'});
end
