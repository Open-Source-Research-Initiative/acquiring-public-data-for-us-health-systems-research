function relation = paRhtPeriodRelation(earliest, latest, windowStart, windowEnd)
%PARHTPERIODRELATION Place YYYY-MM-DD bounds against an inclusive window.
%   A blank bound stays unknown. Use a supported earliest date for a
%   cumulative paid-by observation if it can be placed inside the window.

    earliest = parseDate(earliest);
    latest = parseDate(latest);
    windowStart = parseDate(windowStart);
    windowEnd = parseDate(windowEnd);
    assert(all(~isnat(windowStart) & ~isnat(windowEnd) & windowStart <= windowEnd, 'all'), ...
        'PA_RHT:Window', 'Each comparison window needs ordered local dates.');
    assert(~any(earliest > latest, 'all'), 'PA_RHT:EventBounds', ...
        'The earliest event date exceeds its latest date.');
    outside = latest < windowStart | earliest > windowEnd;
    within = earliest >= windowStart & latest <= windowEnd;
    relation = repmat("indeterminate", size(outside));
    relation(outside) = "outside";
    relation(within) = "within";
end

function value = parseDate(raw)
    raw = string(raw);
    filled = ~ismissing(raw) & strlength(raw) > 0;
    value = NaT(size(raw), 'Format', 'yyyy-MM-dd');
    tokens = regexp(cellstr(raw(filled)), '^\d{4}-\d{2}-\d{2}$', 'once');
    assert(all(~cellfun(@isempty, tokens)), 'PA_RHT:Date', ...
        'Financial dates must use YYYY-MM-DD.');
    value(filled) = datetime(raw(filled), 'InputFormat', 'yyyy-MM-dd');
    assert(all(string(value(filled)) == raw(filled)), 'PA_RHT:Date', ...
        'An input has an invalid calendar date.');
end
