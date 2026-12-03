function rows = readPaRhtCsv(path)
%READPARHTCSV Import study CSV fields as text, preserving blank cells and IDs.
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
