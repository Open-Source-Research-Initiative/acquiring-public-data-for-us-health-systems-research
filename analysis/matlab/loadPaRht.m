function data = loadPaRht()
%LOADPARHT Import and validate the December 2, 2026 Pennsylvania RHTP sources.
%   DATA = LOADPARHT() locates the prepared CSVs from this function's path.
%   DATA.inventory lists the imported tables. No toolbox is required.

    matlabFolder = fileparts(mfilename('fullpath'));
    repositoryRoot = fileparts(fileparts(matlabFolder));
    inputFolder = fullfile(repositoryRoot, 'data', 'pa-rht');
    manifest = readCsv(fullfile(matlabFolder, 'inputs.csv'));
    data = struct();
    importedRows = zeros(height(manifest), 1);
    for i = 1:height(manifest)
        name = char(manifest.matlab_table(i));
        relativePath = char(manifest.relative_csv(i));
        parts = split(string(relativePath), '/');
        csvFile = fullfile(inputFolder, strjoin(parts, filesep));
        rows = readCsv(csvFile);
        expected = split(manifest.expected_columns(i), '|');
        assert(isequal(string(rows.Properties.VariableNames(:)), expected(:)), ...
            'PA_RHT:Schema', 'Column names or order differ in %s.', relativePath);
        assert(height(rows) == str2double(manifest.expected_rows(i)), ...
            'PA_RHT:RowCount', 'Row count differs in %s.', relativePath);

        locator = cellstr(split(manifest.source_locator_columns(i), '|'));
        for j = 1:numel(locator)
            assert(~any(ismissing(rows.(locator{j}))), 'PA_RHT:MissingLocator', ...
                'Missing source locator %s in %s.', locator{j}, relativePath);
        end
        assert(height(unique(rows(:, locator))) == height(rows), ...
            'PA_RHT:DuplicateLocator', 'Duplicate source locator in %s.', relativePath);

        centFields = expected(endsWith(expected, '_cents'));
        for j = 1:numel(centFields)
            field = char(centFields(j));
            rows.(field) = integerCents(rows.(field), relativePath, field);
        end
        data.(name) = rows;
        importedRows(i) = height(rows);
    end

    projects = data.projects;
    keys = regexp(cellstr(projects.record_key), '^PA:[0-9a-f]{20}$', 'once');
    assert(~any(cellfun(@isempty, keys)) && numel(unique(projects.record_key)) == height(projects), ...
        'PA_RHT:ProjectKey', 'Invalid or repeated canonical project key.');
    amounts = projects.listed_amount_usd_cents;
    assert(height(projects) == 179 && all(isfinite(amounts)) && sum(amounts) == 12010676067, ...
        'PA_RHT:Frame', 'The project table differs from the frozen announced-award frame.');
    crosswalk = data.annualCrosswalk;
    linked = ~ismissing(crosswalk.register_record_key);
    assert(all(ismember(crosswalk.register_record_key(linked), projects.record_key)), ...
        'PA_RHT:CrosswalkProject', 'The annual crosswalk contains a project key outside the freeze.');
    [inReport, position] = ismember(crosswalk.workbook_obligation_id, data.useOfFunds.obligation_id);
    assert(all(inReport) && height(crosswalk) == height(data.useOfFunds) && ...
        numel(unique(position)) == height(crosswalk), ...
        'PA_RHT:CrosswalkReport', 'The annual crosswalk and use-of-funds rows do not reconcile.');
    assert(all(crosswalk.report_row == data.useOfFunds.workbook_row(position)) && ...
        isequaln(crosswalk.report_obligation_usd_cents, data.useOfFunds.obligation_cents(position)), ...
        'PA_RHT:CrosswalkLocator', 'A source row or obligation amount differs across the annual tables.');
    nachc = data.nachcCrosswalk;
    linked = ~ismissing(nachc.register_record_key);
    [inFrame, project] = ismember(nachc.register_record_key(linked), projects.record_key);
    assert(all(inFrame) && isequaln(nachc.register_listed_usd_cents(linked), amounts(project)), ...
        'PA_RHT:NachcProject', 'A cross-referenced NACHC award differs from its frozen DHS register record.');
    validatePayeeCandidates(data.payeeCandidates, data.categoryPayees, projects);
    data.inventory = manifest(:, {'matlab_table', 'relative_csv'});
    data.inventory.imported_rows = importedRows;
end

function rows = readCsv(path)
    [fid, errorMessage] = fopen(path, 'rt', 'n', 'UTF-8');
    assert(fid >= 0, 'PA_RHT:InputFile', 'Cannot open %s (%s).', path, errorMessage);
    closeFile = onCleanup(@() fclose(fid));
    firstLine = fgetl(fid);
    assert(ischar(firstLine), 'PA_RHT:Header', 'Missing header in %s.', path);
    % Package headers are unquoted ASCII identifiers. The body follows CSV quoting.
    firstLine = erase(firstLine, char(65279));
    fields = strsplit(firstLine, ',', 'CollapseDelimiters', false);
    assert(all(cellfun(@isvarname, fields)) && numel(unique(fields)) == numel(fields), ...
        'PA_RHT:Header', 'Invalid or repeated header in %s.', path);
    types = repmat({'string'}, 1, numel(fields));
    if isempty(fread(fid, 1, '*uint8'))
        rows = table('Size', [0 numel(fields)], 'VariableTypes', types, 'VariableNames', fields);
        return
    end
    clear closeFile
    opts = delimitedTextImportOptions('NumVariables', numel(fields));
    opts.Encoding = 'UTF-8';
    opts.Delimiter = ',';
    opts.VariableNames = fields;
    opts.VariableTypes = types;
    opts.DataLines = [2 Inf];
    opts.ExtraColumnsRule = 'error';
    opts.ConsecutiveDelimitersRule = 'split';
    opts.LeadingDelimitersRule = 'keep';
    opts.ImportErrorRule = 'error';
    opts = setvaropts(opts, fields, 'WhitespaceRule', 'preserve', ...
        'TreatAsMissing', {}, 'EmptyFieldRule', 'missing', 'QuoteRule', 'remove');
    rows = readtable(path, opts);
end

function cents = integerCents(raw, path, field)
    % A double is exact for each admitted cent value and represents a blank as NaN.
    present = ~ismissing(raw) & strlength(raw) > 0;
    values = raw(present);
    tokens = regexp(cellstr(values), '^-?[0-9]+$', 'once');
    parsed = str2double(values);
    assert(~any(cellfun(@isempty, tokens)) && all(isfinite(parsed) & abs(parsed) < flintmax), ...
        'PA_RHT:Cents', 'Invalid or out-of-range integer cents in %s, column %s.', path, field);
    cents = NaN(size(raw));
    cents(present) = parsed;
end

function validatePayeeCandidates(queue, payees, projects)
    locator = {'source_id', 'source_row'};
    [foundSource, source] = ismember(queue(:, locator), payees(:, locator));
    assert(all(foundSource) && numel(unique(source)) == height(payees), ...
        'PA_RHT:CandidateSource', 'The review queue must cover every displayed PennWATCH source row.');
    % PennWATCH displays name and mailing address in the same source field.
    namePrefixMatches = arrayfun(@(display, name) startsWith(display, name + " "), ...
        payees.payee(source), queue.payee_name);
    assert(all(namePrefixMatches) && ...
        all(queue.payment_date == payees.payment_date(source)) && ...
        all(queue.report_fiscal_year == payees.report_fiscal_year(source)), ...
        'PA_RHT:CandidateSourceFields', 'A candidate row differs from its cited payee record.');

    hasCandidate = ~ismissing(queue.register_record_key);
    [foundProject, project] = ismember(queue.register_record_key(hasCandidate), projects.record_key);
    assert(all(foundProject) && all(queue.register_recipient_label(hasCandidate) == projects.recipient_label(project)), ...
        'PA_RHT:CandidateProject', 'A proposed register key or recipient label differs from the frozen frame.');
    pairs = queue(hasCandidate, {'source_id', 'source_row', 'register_record_key'});
    abstained = source(~hasCandidate);
    assert(height(unique(pairs)) == height(pairs) && numel(unique(abstained)) == numel(abstained) ...
        && ~any(ismember(abstained, source(hasCandidate))), ...
        'PA_RHT:CandidateMultiplicity', 'A source row must have distinct candidates or one abstention.');

    candidateCount = accumarray(source, double(hasCandidate), [height(payees) 1]);
    expectedStatus = repmat("no_name_candidate", height(payees), 1);
    expectedStatus(candidateCount == 1) = "one_registered_candidate";
    expectedStatus(candidateCount > 1) = "multiple_registered_candidates";
    assert(all(queue.candidate_status == expectedStatus(source)) && ...
        all(queue.evidence_status == "issued_to_payee_project_allocation_unresolved"), ...
        'PA_RHT:CandidateStatus', 'Candidate status differs from the source-row grouping or financial evidence status.');
end
