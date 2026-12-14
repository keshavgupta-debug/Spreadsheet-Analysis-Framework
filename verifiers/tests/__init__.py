from .tc01_sheet_structure import TC01SheetStructure
from .tc02_row_bounds import TC02RowBounds
from .tc03_sno_continuity import TC03SNoContinuity
from .tc04_column_count import TC04ColumnCount
from .tc05_review_headers import TC05ReviewHeaders
from .tc06_base_data_parity import TC06BaseDataParity
from .tc07_mapping_format import TC07MappingFormat
from .tc08_core_word_loss import TC08CoreWordLoss
from .tc09_native_pipes import TC09NativeSynonymPipes
from .tc10_translit_pipes import TC10TransliterationPipes
from .tc11_strict_option_a import TC11StrictOptionA
from .tc12_error_tokens import TC12ErrorTokens
from .tc13_mirror_parity import TC13MirrorParity

ALL_TEST_CLASSES = [
    TC01SheetStructure,
    TC02RowBounds,
    TC03SNoContinuity,
    TC04ColumnCount,
    TC05ReviewHeaders,
    TC06BaseDataParity,
    TC07MappingFormat,
    TC08CoreWordLoss,
    TC09NativeSynonymPipes,
    TC10TransliterationPipes,
    TC11StrictOptionA,
    TC12ErrorTokens,
    TC13MirrorParity
]

__all__ = ["ALL_TEST_CLASSES"]
