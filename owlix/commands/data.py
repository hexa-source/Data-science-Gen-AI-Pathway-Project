
import pandas as pd
import argparse
from pathlib import Path

from owlix.shell.context import load_dataframe, save_dataframe


# ============================================================
# 1. ARGUMENT PARSER
# ============================================================

def _parser_builder():

    parser = argparse.ArgumentParser(
        prog="data",
        description="OWLIX dataframe operations",
        add_help="data instance"
    )

    parser.add_argument(
        "--load",
        metavar="FILE",
        help="Load dataset into OWLIX terminal"
    )

    parser.add_argument(
        "--shape",
        action="store_true",
        help="Display dataframe dimensions"
    )

    parser.add_argument(
        "--columns",
        action="store_true",
        help="Display list of columns"
    )

    parser.add_argument(
        "--dtypes",
        action="store_true",
        help="Display data types"
    )

    parser.add_argument(
        "--info",
        action="store_true",
        help="Display dataframe information"
    )

    parser.add_argument(
        "--describe",
        action="store_true",
        help="Generate descriptive statistics"
    )

    parser.add_argument(
        "--describeall",
        action="store_true",
        help="Generate descriptive statistics including object columns"
    )

    parser.add_argument(
        "--head",
        type=int,
        nargs="?",
        const=5,
        metavar="N",
        help="Display first N rows"
    )

    parser.add_argument(
        "--tail",
        type=int,
        nargs="?",
        const=5,
        metavar="N",
        help="Display last N rows"
    )

    parser.add_argument(
        "--null",
        action="store_true",
        help="Check for null/NaN values"
    )

    parser.add_argument(
        "--duplicate",
        action="store_true",
        help="Check for duplicate values"
    )

    parser.add_argument(
        "--rmnull",
        action="store_true",
        help="Remove null/NaN missing values"
    )

    parser.add_argument(
        "--rmduplicate",
        action="store_true",
        help="Remove duplicates"
    )

    parser.add_argument(
        "--group",
        metavar="COLUMN",
        help="Column to group the dataset by"
    )

    parser.add_argument(
        "--by",
        metavar="COLUMN",
        help="Column to aggregate after grouping"
    )

    parser.add_argument(
        "--value-counts",
        metavar="COLUMN",
        help="Count frequency of unique values in a column"
    )

    parser.add_argument(
        "--reset-index",
        action="store_true",
        help="Reset the DataFrame index"
    )

    parser.add_argument(
        "--sample",
        type=int,
        nargs="?",
        const=5,
        metavar="N",
        help="Display N randomly selected rows"
    )

    parser.add_argument(
        "--save",
        metavar="FILE",
        help="Save the operation result or active dataset"
    )

    # GROUP AGGREGATION OPTIONS

    group_agg = parser.add_mutually_exclusive_group()

    group_agg.add_argument(
        "-mean",
        dest="group_agg",
        action="store_const",
        const="mean",
        help="Calculate group means"
    )

    group_agg.add_argument(
        "-mode",
        dest="group_agg",
        action="store_const",
        const="mode",
        help="Calculate group modes"
    )

    group_agg.add_argument(
        "-med",
        dest="group_agg",
        action="store_const",
        const="median",
        help="Calculate group medians"
    )

    group_agg.add_argument(
        "-sum",
        dest="group_agg",
        action="store_const",
        const="sum",
        help="Calculate group sums"
    )

    group_agg.add_argument(
        "-counts",
        dest="group_agg",
        action="store_const",
        const="count",
        help="Count observations in each group"
    )

    parser.add_argument(
        "--sort",
        nargs="+",
        metavar="COLUMN",
        help="Sort the dataset by one or more columns"
    )

    parser.add_argument(
        "--descending",
        action="store_true",
        help="Sort in descending order"
    )

    parser.add_argument(
        "--filter",
        metavar="COLUMN"
    )

    filter_group = parser.add_mutually_exclusive_group()

    filter_group.add_argument("--gt", dest="gt")
    filter_group.add_argument("--lt", dest="lt")
    filter_group.add_argument("--eq", dest="eq")
    filter_group.add_argument("--ne", dest="ne")
    filter_group.add_argument("--ge", dest="ge")
    filter_group.add_argument("--le", dest="le")

    parser.add_argument(
        "--fillnull",
        metavar="METHOD",
        choices=["mean", "median", "mode"],
        help="Fill missing values using a statistical method"
    )

    parser.add_argument(
        "--column",
        metavar="COLUMN",
        help="Specify the column to process"
    )

    parser.add_argument(
        "--fill-value",
        metavar="VALUE",
        help="Specify a constant value for filling missing data"
    )

    parser.add_argument(
        "--correlation",
        action="store_true",
        help="Calculate correlations between numerical columns"
    )

    parser.add_argument(
        "--corr-method",
        choices=["pearson", "spearman", "kendall"],
        default="pearson",
        help="Specify the correlation method"
    )


    # Session inspection commands
    session_group = parser.add_mutually_exclusive_group()

    session_group.add_argument(
        "--session",
        action="store_true",
        help="Display the complete OWLIX data session information."
    )

    session_group.add_argument(
        "--active",
        action="store_true",
        help="Display information about the active dataset."
    )

    session_group.add_argument(
        "--registry",
        action="store_true",
        help="List all datasets registered in the current session."
    )

    session_group.add_argument(
        "--last-result",
        action="store_true",
        help="Display the most recent data operation result."
    )

    session_group.add_argument(
        "--result-info",
        action="store_true",
        help="Display metadata about the most recent operation result."
    )


    return parser


# ============================================================
# 2. COMMON RESULT HANDLER
# ============================================================


def finalize_result(
    result,
    args,
    context,
    operation="Operation",
    description=None
):
    """Display, store and optionally save a data operation result."""

    # Convert Series to DataFrame
    if isinstance(result, pd.Series):
        result = result.to_frame()

    # Ensure the result is a DataFrame
    if not isinstance(result, pd.DataFrame):
        print("Error: Operation did not produce a valid DataFrame.")
        return

    # Store the latest result and its metadata
    context.set_last_result(
        result=result,
        operation=operation,
        description=description,
        source_dataset=context.active_dataframe_name
    )

    # Display result
    print(result)

    print(f"\nRows: {result.shape[0]}")
    print(f"Columns: {result.shape[1]}")

    # Save result if --save was provided
    if args.save:
        save_dataframe(result, args.save)
        print(f"\nResult saved successfully: {args.save}")


# ============================================================
# 3. DATA COMMAND
# ============================================================

def data_command(arguments, context):

    parser = _parser_builder()

    try:
        args = parser.parse_args(arguments)

    except SystemExit:
        return

        
    # --------------------------------
    # SESSION INSPECTION
    # --------------------------------

    # Display complete session information
    if args.session:

        print("\n========== OWLIX DATA SESSION ==========")

        # Active dataset
        active = context.get_active_info()

        print("\n[ACTIVE DATASET]")

        if active:
            print(f"Name: {active['name']}")
            print(f"Shape: {active['shape']}")
            print(f"Rows: {active['rows']}")
            print(f"Columns: {active['columns']}")
        else:
            print("No active dataset.")

        # Dataset registry
        print("\n[DATASET REGISTRY]")

        registry = context.get_registry_info()

        if registry:
            for name, info in registry.items():
                status = "ACTIVE" if info["active"] else "STORED"

                print(
                    f"{name} | "
                    f"Shape: {info['shape']} | "
                    f"Status: {status}"
                )
        else:
            print("No datasets registered.")

        # Last result
        print("\n[LAST OPERATION RESULT]")

        if context.has_result():
            print(context.get_last_result())
        else:
            print("No previous operation result.")

        # Result metadata
        print("\n[RESULT METADATA]")

        metadata = context.get_result_metadata()

        if metadata:
            for key, value in metadata.items():
                print(f"{key}: {value}")
        else:
            print("No result metadata available.")

        print("\n========================================")

        return


    # Display active dataset information
    if args.active:

        active = context.get_active_info()

        if active is None:
            print("No active dataset.")
            return

        print("\n========== ACTIVE DATASET ==========")
        print(f"Name: {active['name']}")
        print(f"Shape: {active['shape']}")
        print(f"Rows: {active['rows']}")
        print(f"Columns: {active['columns']}")

        dataframe = context.get_dataframe()

        print("\nColumns:")
        print(list(dataframe.columns))

        print("\nPreview:")
        print(dataframe.head())

        return


    # Display dataset registry
    if args.registry:

        registry = context.get_registry_info()

        if not registry:
            print("No datasets registered.")
            return

        print("\n========== DATASET REGISTRY ==========")

        for name, info in registry.items():

            status = "ACTIVE" if info["active"] else "STORED"

            print(
                f"{name} | "
                f"Rows: {info['rows']} | "
                f"Columns: {info['columns']} | "
                f"Status: {status}"
            )

        return


    # Display latest operation result
    if args.last_result:

        if not context.has_result():
            print("No previous operation result.")
            return

        print("\n========== LAST OPERATION RESULT ==========")
        print(context.get_last_result())

        return


    # Display latest result metadata
    if args.result_info:

        metadata = context.get_result_metadata()

        if not metadata:
            print("No result metadata available.")
            return

        print("\n========== RESULT INFORMATION ==========")

        for key, value in metadata.items():
            print(f"{key}: {value}")

        return


    # --------------------------------------------------------
    # LOAD DATASET
    # --------------------------------------------------------

    if args.load:

        try:
            df = load_dataframe(args.load)

            name = Path(args.load).stem

            context.set_dataframe(name, df)

            print("\nDataset loaded successfully.")
            print(f"Dataset: {name}")
            print(f"Rows: {df.shape[0]:,}")
            print(f"Columns: {df.shape[1]:,}")

        except Exception as exc:
            print(f"data: unable to load dataset: {exc}")

        return

    # --------------------------------------------------------
    # GET ACTIVE DATAFRAME
    # --------------------------------------------------------

    df = context.get_dataframe()

    if df is None:
        print("data: no dataset is currently loaded.")
        return

    # --------------------------------------------------------
    # SHAPE
    # --------------------------------------------------------

    if args.shape:

        print(df.shape)
        return

    # --------------------------------------------------------
    # INFO
    # --------------------------------------------------------

    elif args.info:

        df.info()
        return

    # --------------------------------------------------------
    # COLUMNS
    # --------------------------------------------------------

    elif args.columns:

        print(df.columns.tolist())
        return

    # --------------------------------------------------------
    # DESCRIBE
    # --------------------------------------------------------

    elif args.describe:

        try:
            result = df.describe()

            finalize_result(
                result, args, operation="Descriptive Statistics"
            )

        except Exception as exc:
            print(f"data: describe failed: {exc}")

        return

    # --------------------------------------------------------
    # DESCRIBE ALL
    # --------------------------------------------------------

    elif args.describeall:

        try:
            result = df.describe(include="all")

            finalize_result(
                result, args,
                operation="Descriptive Statistics (All Columns)"
            )

        except Exception as exc:
            print(f"data: describe-all failed: {exc}")

        return

    # --------------------------------------------------------
    # DATA TYPES
    # --------------------------------------------------------

    elif args.dtypes:

        print("\nColumns Data Types")
        print("-" * 50)
        print(df.dtypes.to_string())

        return

    # --------------------------------------------------------
    # VALUE COUNTS
    # --------------------------------------------------------

    elif args.value_counts:

        column = args.value_counts

        if column not in df.columns:
            print(f"data: column '{column}' does not exist.")
            return

        try:
            result = (
                df[column]
                .value_counts()
                .rename_axis(column)
                .reset_index(name="count")
            )

            finalize_result(
                result,
                args,
                context,
                operation="Value Counts",
                description="Calculated frequency counts for the selected column."
            )

        except Exception as exc:
            print(f"data: value counts failed: {exc}")

        return

    # --------------------------------------------------------
    # RESET INDEX
    # --------------------------------------------------------

    elif args.reset_index:

        result = df.reset_index()

        context.set_dataframe(
            context.active_dataframe_name,
            result
        )

        finalize_result(
            result, args, operation="Reset Index"
        )

        return

    # --------------------------------------------------------
    # HEAD
    # --------------------------------------------------------

    elif args.head is not None:

        if args.head <= 0:
            print("data: number of rows must be greater than zero.")
            return

        result = df.head(args.head)

        finalize_result(
            result, args, operation="Head"
        )

        return

    # --------------------------------------------------------
    # TAIL
    # --------------------------------------------------------

    elif args.tail is not None:

        if args.tail <= 0:
            print("data: number of rows must be greater than zero.")
            return

        result = df.tail(args.tail)

        finalize_result(
            result, args, operation="Tail"
        )

        return

    # --------------------------------------------------------
    # GROUPBY
    # --------------------------------------------------------

    elif args.group:

        group_column = args.group
        by_column = args.by
        operation = args.group_agg

        if group_column not in df.columns:
            print(f"data: column '{group_column}' does not exist.")
            return

        if by_column and by_column not in df.columns:
            print(f"data: column '{by_column}' does not exist.")
            return

        grouped = df.groupby(group_column)

        try:

            if operation == "mean":

                if not by_column:
                    print("data: -mean requires --by COLUMN.")
                    return

                result = grouped[by_column].mean()

            elif operation == "median":

                if not by_column:
                    print("data: -med requires --by COLUMN.")
                    return

                result = grouped[by_column].median()

            elif operation == "sum":

                if not by_column:
                    print("data: -sum requires --by COLUMN.")
                    return

                result = grouped[by_column].sum()

            elif operation == "mode":

                if not by_column:
                    print("data: -mode requires --by COLUMN.")
                    return

                result = grouped[by_column].agg(
                    lambda x: (
                        x.mode().iloc[0]
                        if not x.mode().empty
                        else None
                    )
                )

            elif operation == "count":

                if by_column:
                    result = grouped[by_column].count()
                else:
                    result = grouped.size()

            else:

                result = grouped.size()

            result = result.reset_index()

            finalize_result(
                result,
                args,
                context,
                operation="GroupBy",
                description="Grouped dataset and applied the selected aggregation."
            )

        except Exception as exc:
            print(f"data: group operation failed: {exc}")

        return

    # --------------------------------------------------------
    # SORT
    # --------------------------------------------------------

    elif args.sort:

        columns = args.sort

        missing_columns = [
            column for column in columns
            if column not in df.columns
        ]

        if missing_columns:
            print(f"data: unknown columns: {missing_columns}")
            return

        try:

            result = df.sort_values(
                by=columns,
                ascending=not args.descending
            )

            finalize_result(
                result,
                args,
                context,
                operation="Sort",
                description="Sorted dataset by selected column."
            )
        except Exception as exc:
            print(f"data: sorting failed: {exc}")

        return

    # --------------------------------------------------------
    # FILTER
    # --------------------------------------------------------

    elif args.filter:

        column = args.filter

        if column not in df.columns:
            print(f"data: column '{column}' does not exist.")
            return

        operators = {
            "gt": args.gt,
            "lt": args.lt,
            "eq": args.eq,
            "ne": args.ne,
            "ge": args.ge,
            "le": args.le
        }

        selected = [
            (operator, value)
            for operator, value in operators.items()
            if value is not None
        ]

        if not selected:
            print("data: specify a comparison operator.")
            return

        operator, value = selected[0]

        series = df[column]

        try:

            if pd.api.types.is_numeric_dtype(series):
                value = pd.to_numeric(value)

            comparisons = {
                "gt": lambda: series > value,
                "lt": lambda: series < value,
                "eq": lambda: series == value,
                "ne": lambda: series != value,
                "ge": lambda: series >= value,
                "le": lambda: series <= value
            }

            result = df[comparisons[operator]()]

            finalize_result(
                result,
                args,
                context,
                operation="Filter",
                description="Filtered dataset using the specified condition."
            )

        except (TypeError, ValueError) as exc:
            print(f"data: invalid filtering condition: {exc}")

        return

    # --------------------------------------------------------
    # SAMPLE
    # --------------------------------------------------------

    elif args.sample is not None:

        if args.sample <= 0:
            print("data: sample size must be greater than zero.")
            return

        if args.sample > len(df):
            print(
                f"data: cannot sample {args.sample} rows "
                f"from a dataset containing {len(df)} rows."
            )
            return

        result = df.sample(n=args.sample)

        finalize_result(
            result,
            args,
            context,
            operation="Sample",
            description="Generated a random sample from the dataset."
        )

        return

    # --------------------------------------------------------
    # NULL ANALYSIS
    # --------------------------------------------------------

    elif args.null:

        print("\nMissing Values")
        print("-" * 50)

        result = df.isnull().sum()

        print(result.to_string())
        print(f"\nTotal missing values: {result.sum()}")

        return

    # --------------------------------------------------------
    # DUPLICATE ANALYSIS
    # --------------------------------------------------------

    elif args.duplicate:

        result = df.duplicated().sum()

        print("\nDuplicates Analysis")
        print("-" * 50)
        print(f"Total rows: {len(df):,}")
        print(f"Duplicate rows: {result:,}")
        print(f"Unique rows: {len(df) - result:,}")

        return

    # --------------------------------------------------------
    # FILL MISSING VALUES
    # --------------------------------------------------------

    elif args.fillnull is not None or args.fill_value is not None:

        if not args.column:
            print("data: specify a column using --column.")
            return

        column = args.column

        if column not in df.columns:
            print(f"data: column '{column}' does not exist.")
            return

        if args.fillnull is not None and args.fill_value is not None:
            print("data: use either --fillnull or --fill-value, not both.")
            return

        missing_before = df[column].isna().sum()

        if missing_before == 0:
            print(f"data: column '{column}' has no missing values.")
            return

        try:

            if args.fill_value is not None:

                fill_value = args.fill_value

                if pd.api.types.is_numeric_dtype(df[column]):
                    fill_value = pd.to_numeric(fill_value)

            elif args.fillnull == "mean":

                if not pd.api.types.is_numeric_dtype(df[column]):
                    print("data: mean can only be used on numerical columns.")
                    return

                fill_value = df[column].mean()

            elif args.fillnull == "median":

                if not pd.api.types.is_numeric_dtype(df[column]):
                    print("data: median can only be used on numerical columns.")
                    return

                fill_value = df[column].median()

            else:

                modes = df[column].mode(dropna=True)

                if modes.empty:
                    print("data: no mode available for this column.")
                    return

                fill_value = modes.iloc[0]

            df[column] = df[column].fillna(fill_value)

            print(f"Column: {column}")
            print(f"Missing values filled: {missing_before}")
            print(f"Remaining missing values: {df[column].isna().sum()}")

            finalize_result(
                df, args, operation="Missing Values Updated"
            )

        except (TypeError, ValueError) as exc:
            print(f"data: unable to fill missing values: {exc}")

        return

    # --------------------------------------------------------
    # REMOVE MISSING VALUES
    # --------------------------------------------------------

    elif args.rmnull:

        before = len(df)

        df.dropna(inplace=True)

        removed = before - len(df)

        print(f"Rows removed: {removed:,}")
        print(f"Remaining rows: {len(df):,}")

        finalize_result(
            df, args, operation="Remove Missing Values"
        )

        return

    # --------------------------------------------------------
    # REMOVE DUPLICATES
    # --------------------------------------------------------

    elif args.rmduplicate:

        before = len(df)

        df.drop_duplicates(inplace=True)

        removed = before - len(df)

        print(f"Duplicate rows removed: {removed:,}")
        print(f"Remaining rows: {len(df):,}")

        finalize_result(
            df, args, operation="Remove Duplicates"
        )

        return

    # --------------------------------------------------------
    # CORRELATION
    # --------------------------------------------------------

    elif args.correlation:

        numeric_df = df.select_dtypes(include="number")

        if numeric_df.shape[1] < 2:
            print(
                "data: correlation requires at least "
                "two numerical columns."
            )
            return

        try:

            result = numeric_df.corr(
                method=args.corr_method
            )

            finalize_result(
                result,
                args,
                context,
                operation=f"{args.corr_method.capitalize()} Correlation"
            )

        except Exception as exc:
            print(f"data: correlation failed: {exc}")

        return

    # --------------------------------------------------------
    # STANDALONE SAVE
    # --------------------------------------------------------

    elif args.save:

        try:

            saved_path = save_dataframe(df, args.save)

            print("\nDataset saved successfully.")
            print(f"Location: {saved_path.resolve()}")

        except Exception as exc:
            print(f"data: unable to save dataset: {exc}")

        return

    # --------------------------------------------------------
    # HELP
    # --------------------------------------------------------

    else:

        parser.print_help()


# ============================================================
# 4. DATA COMMAND HANDLER
# ============================================================

def create_data_handler(context):

    def handler(arguments):
        data_command(arguments, context)

    return handler
