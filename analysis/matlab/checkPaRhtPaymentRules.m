function cases = checkPaRhtPaymentRules()
%CHECKPARHTPAYMENTRULES Exercise the protocol using reviewed public controls.
%   Facts in the case table are documentary judgments. The checks combine
%   them without inferring an adjudication from an amount, name, or code.

    matlabFolder = fileparts(mfilename('fullpath'));
    root = fileparts(fileparts(matlabFolder));
    cases = readPaRhtCsv(fullfile(root, 'data', 'pa-rht', ...
        'payment-comparison', 'four-state-rule-controls.csv'));
    cases.period_relation = paRhtPeriodRelation(cases.event_earliest_date, ...
        cases.event_latest_date, cases.period_start, cases.period_end);
    supported = cases.actual_positive_payment == "1" & cases.rht_payer_route == "1" & ...
        cases.documented_project_link == "1" & cases.access_status == "public" & ...
        cases.period_relation == "within";
    cases.decision = repmat("unresolved", height(cases), 1);
    cases.decision(supported) = "verified_positive";
    assert(all(cases.period_relation == cases.expected_period_relation & ...
        cases.decision == cases.expected_decision), ...
        'PA_RHT:StressTest', 'A public control did not meet its expected decision.');
end
