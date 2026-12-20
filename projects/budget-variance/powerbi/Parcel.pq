// Create a Text parameter named CsvPath for the local data.csv file.
let
    Source = Csv.Document(File.Contents(CsvPath),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Drivers = {"units", "share", "standard_price", "priority_price",
               "standard_cost", "priority_cost", "fixed"},
    Numbers = Drivers & List.Transform(Drivers, each "budget_" & _),
    Expected = {"month", "phase"} & Numbers,
    ActualHeaders = Table.ColumnNames(Headers),
    Schema = if List.IsEmpty(List.Difference(Expected, ActualHeaders))
            and List.IsEmpty(List.Difference(ActualHeaders, Expected))
        then Headers else error "Check the data.csv header against the parcel model.",
    WithDates = Table.TransformColumns(Schema, {
        {"month", each Date.FromText(_, [Format="yyyy-MM-dd", Culture="en-US"]), type date},
        {"phase", each Text.Trim(_), type text}
    }),
    Typed = Table.TransformColumnTypes(WithDates,
        List.Transform(Numbers, each {_, type number}), "en-US"),
    Months = List.Transform({1..12}, each #date(2026, _, 1)),
    Complete = if Table.RowCount(Typed) = 12
            and List.IsEmpty(List.Difference(Months, Typed[month]))
        then Typed else error "Expected exactly one month-start record per month of 2026.",
    Invalid = Table.SelectRows(Complete, (r) =>
        List.NonNullCount(Record.FieldValues(r)) <> List.Count(Expected)
        or r[phase] <> (if Date.Month(r[month]) <= 6 then "Actual" else "Forecast")
        or List.AnyTrue(List.Transform(Numbers, (n) => Record.Field(r, n) < 0))
        or r[share] > 1 or r[budget_share] > 1
        or Number.Mod(r[units], 1) <> 0 or Number.Mod(r[budget_units], 1) <> 0
    ),
    Checked = if Table.IsEmpty(Invalid) then Complete
        else error "Check missing values, phase labels, nonnegative inputs, shares and whole parcel counts.",
    Final = Table.TransformColumnTypes(Checked,
        {{"units", Int64.Type}, {"budget_units", Int64.Type}})
in
    Table.Sort(Final, {{"month", Order.Ascending}})
