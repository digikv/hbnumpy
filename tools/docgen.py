# hbnumpy documentation generator
#
# Writes contrib/hbnumpy/doc/en/*.txt (hbdoc format) and
# contrib/hbnumpy/tests/docex.prg - every example line of the form
#    ? <expr>   // --> <expected>
# becomes a check, so the documentation is verified by running docex.prg.
# Expected value: [..] = nd_ToString() text, "..." string, .T./.F., NIL,
# otherwise a number (compared with small relative tolerance).
#
# usage: python tools/docgen.py .      (from the repository root)

import os, sys, re

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
DOCS = []          # (file, entry dict)


def F(file, name, sub, one, syn, args=(), ret=None, desc='', ex=(), see=(), comp=None):
    DOCS.append((file, dict(name=name, sub=sub, one=one, syn=syn, args=list(args), ret=ret,
                            desc=desc.strip('\n'), ex=list(ex), see=list(see), comp=comp)))


ND = '<pND>'
A_ND = ('<pND>', 'ND array (pointer returned by nd_*() functions) or TNDArray object')
A_AXIS = ('<nAxis>', 'optional 1-based axis, negative counts from the end;\n'
                     'without it the whole array is used')

# =====================================================================
# creation and conversion
# =====================================================================
C = 'create'
S = 'Creation and conversion'
F(C, 'nd_Create()', S, 'create ND array filled with a value',
  'nd_Create( <nLen>|<aShape> [, <nFill>=0] ) --> pND',
  [('<nLen>|<aShape>', 'length of 1D array or array with sizes of each dimension\n(at most 32 dimensions)'),
   ('<nFill>', 'initial value of all elements, default 0')],
  ('<pND>', 'new ND array'),
  '''ND arrays hold numbers (C double) in one contiguous block of memory,
row by row. They are released automatically when no longer referenced.''',
  ['? nd_ToString( nd_Create( { 2, 3 }, 7 ) )   // --> [[7, 7, 7], [7, 7, 7]]',
   '? nd_ToString( nd_Create( 3 ) )   // --> [0, 0, 0]'],
  ['nd_Zeros()', 'nd_Ones()', 'nd_FromArray()'])
F(C, 'nd_Zeros()', S, 'create ND array of zeros',
  'nd_Zeros( <nLen>|<aShape> ) --> pND',
  [('<nLen>|<aShape>', 'length of 1D array or array of dimension sizes')], ('<pND>', 'new ND array'), '',
  ['? nd_ToString( nd_Zeros( 3 ) )   // --> [0, 0, 0]'], ['nd_Ones()', 'nd_Create()'])
F(C, 'nd_Ones()', S, 'create ND array of ones',
  'nd_Ones( <nLen>|<aShape> ) --> pND',
  [('<nLen>|<aShape>', 'length of 1D array or array of dimension sizes')], ('<pND>', 'new ND array'), '',
  ['? nd_ToString( nd_Ones( { 2, 2 } ) )   // --> [[1, 1], [1, 1]]'], ['nd_Zeros()', 'nd_Eye()'])
F(C, 'nd_Eye()', S, 'identity matrix',
  'nd_Eye( <nRows> [, <nCols>=<nRows>] ) --> pND',
  [('<nRows>', 'number of rows'), ('<nCols>', 'number of columns, default square matrix')],
  ('<pND>', 'matrix with ones on the main diagonal'), '',
  ['? nd_ToString( nd_Eye( 2 ) )   // --> [[1, 0], [0, 1]]',
   '? nd_ToString( nd_Eye( 2, 3 ) )   // --> [[1, 0, 0], [0, 1, 0]]'], ['nd_Diag()'])
F(C, 'nd_FromArray()', S, 'create ND array from Harbour array',
  'nd_FromArray( <aNumbers> ) --> pND',
  [('<aNumbers>', 'array of numbers, or nested arrays of numbers with regular\nshape (all rows of the same length)')],
  ('<pND>', 'new ND array'),
  '''{ 1, 2, 3 } gives 1D array of shape {3}, { { 1, 2 }, { 3, 4 } } gives
2D array (matrix) of shape {2, 2}. Irregular nested arrays or non
numeric values raise run-time error.''',
  ['x := nd_FromArray( { { 1, 2, 3 }, { 4, 5, 6 } } )',
   '? hb_ValToExp( nd_Shape( x ) )   // --> "{2, 3}"',
   '? nd_Get( x, 2, 3 )   // --> 6'], ['nd_ToArray()', 'NDArray()'])
F(C, 'nd_ToArray()', S, 'convert ND array to Harbour array',
  'nd_ToArray( <pND> ) --> aNumbers', [A_ND],
  ('<aNumbers>', 'array of numbers, nested arrays for more dimensions'), '',
  ['a := nd_ToArray( nd_FromArray( { { 1, 2 }, { 3, 4 } } ) )',
   '? a[ 2 ][ 1 ]   // --> 3', '? Len( a )   // --> 2'], ['nd_FromArray()'])
F(C, 'nd_Range()', S, 'evenly spaced values, both ends included',
  'nd_Range( <nFrom>, <nTo> [, <nStep>=1] ) --> pND',
  [('<nFrom>', 'first value'), ('<nTo>', 'last value (included when reached)'),
   ('<nStep>', 'step, can be negative or fractional')],
  ('<pND>', '1D array'),
  '''Works like FOR <i> := <nFrom> TO <nTo> STEP <nStep>. Note that NumPy
arange() excludes the end value.''',
  ['? nd_ToString( nd_Range( 1, 5 ) )   // --> [1, 2, 3, 4, 5]',
   '? nd_ToString( nd_Range( 0, 1, 0.25 ) )   // --> [0, 0.25, 0.5, 0.75, 1]',
   '? nd_ToString( nd_Range( 5, 1, -2 ) )   // --> [5, 3, 1]'], ['nd_Linspace()'],
  'NumPy arange() excludes the end value, nd_Range() includes it.')
F(C, 'nd_Linspace()', S, 'given number of evenly spaced values',
  'nd_Linspace( <nFrom>, <nTo>, <nCount> ) --> pND',
  [('<nFrom>', 'first value'), ('<nTo>', 'last value'), ('<nCount>', 'number of values')],
  ('<pND>', '1D array, both ends included'), '',
  ['? nd_ToString( nd_Linspace( 0, 1, 5 ) )   // --> [0, 0.25, 0.5, 0.75, 1]'], ['nd_Range()'])
F(C, 'nd_Copy()', S, 'copy of ND array',
  'nd_Copy( <pND> ) --> pND', [A_ND], ('<pND>', 'independent copy'),
  '''Assignment of ND array to another variable does not copy the data -
both variables refer to the same array. Use nd_Copy() before changing
an array in place with nd_Set() or nd_Fill().''',
  ['x := nd_Ones( 2 )', 'y := nd_Copy( x )', 'nd_Fill( y, 5 )', '? nd_ToString( x )   // --> [1, 1]'],
  ['nd_Set()', 'nd_Fill()'])
F(C, 'nd_IsND()', S, 'check if value is ND array',
  'nd_IsND( <xValue> ) --> lIsND', [('<xValue>', 'any value')],
  ('<lIsND>', '.T. for ND array or TNDArray object'), '',
  ['? nd_IsND( nd_Zeros( 1 ) )   // --> .T.', '? nd_IsND( { 1 } )   // --> .F.'])
F(C, 'nd_Shape()', S, 'sizes of all dimensions',
  'nd_Shape( <pND> ) --> aShape', [A_ND], ('<aShape>', 'array with size of each dimension'), '',
  ['? hb_ValToExp( nd_Shape( nd_Zeros( { 2, 3, 4 } ) ) )   // --> "{2, 3, 4}"'], ['nd_NDim()', 'nd_Size()'])
F(C, 'nd_NDim()', S, 'number of dimensions',
  'nd_NDim( <pND> ) --> nDimensions', [A_ND], ('<nDimensions>', '1 for vector, 2 for matrix ...'), '',
  ['? nd_NDim( nd_Zeros( { 2, 3, 4 } ) )   // --> 3'], ['nd_Shape()'])
F(C, 'nd_Size()', S, 'total number of elements',
  'nd_Size( <pND> ) --> nElements', [A_ND], ('<nElements>', 'product of all dimension sizes'), '',
  ['? nd_Size( nd_Zeros( { 2, 3, 4 } ) )   // --> 24'], ['nd_Len()'])
F(C, 'nd_Len()', S, 'size of the first dimension',
  'nd_Len( <pND> ) --> nLen', [A_ND], ('<nLen>', 'number of elements of 1D array, rows of matrix'), '',
  ['? nd_Len( nd_Zeros( { 2, 3 } ) )   // --> 2'], ['nd_Size()'])
F(C, 'nd_ToString()', S, 'ND array as text',
  'nd_ToString( <pND> [, <nDecimals>] ) --> cText',
  [A_ND, ('<nDecimals>', 'fixed number of decimals, default shortest form with up\nto 10 significant digits')],
  ('<cText>', 'text like "[[1, 2], [3, 4]]"; NaN and infinity are shown\nas nan, inf, -inf'), '',
  ['? nd_ToString( nd_FromArray( { 1.5, 2 } ) )   // --> [1.5, 2]',
   '? nd_ToString( nd_FromArray( { 1.5, 2 } ), 2 )   // --> [1.50, 2.00]',
   '? nd_ToString( nd_Div( nd_FromArray( { 1, 0 } ), 0 ) )   // --> [inf, nan]'], ['nd_Str()'])
F(C, 'nd_Val()', S, 'convert text with scientific notation to number',
  'nd_Val( <cNumber> ) --> nValue', [('<cNumber>', 'number as text, e.g. "4.33E-36", "1e5", "-2.5e+3"')],
  ('<nValue>', 'number'),
  '''Standard Val() ignores the exponent ( Val( "4.33E-36" ) returns 4.33 ),
nd_Val() converts such text correctly. Decimal separator is ".".''',
  ['? nd_Val( "-2.5e+3" )   // --> -2500', '? nd_Val( "4.33E-36" ) * 10 ^ 36   // --> 4.33'],
  ['nd_Str()'])
F(C, 'nd_Str()', S, 'convert number to text, scientific notation when needed',
  'nd_Str( <nValue> [, <nDigits>=15] ) --> cText',
  [('<nValue>', 'number'), ('<nDigits>', 'significant digits, 1 to 17')],
  ('<cText>', 'shortest text, scientific notation for very small or large values'),
  '''Str() shows very small numbers as 0.00 and very large ones as
asterisks, nd_Str() keeps their value readable.''',
  ['? nd_Str( nd_Val( "4.33E-36" ) )   // --> "4.33e-36"', '? nd_Str( 123.456 )   // --> "123.456"'],
  ['nd_Val()', 'nd_ToString()'])

# =====================================================================
# access and shape
# =====================================================================
C = 'access'
S = 'Element access and shape'
F(C, 'nd_Get()', S, 'get element or sub-array',
  'nd_Get( <pND>, <nIdx1> [, <nIdx2>, ...] ) --> nValue | pND',
  [A_ND, ('<nIdx1>, ...', '1-based indexes, negative counts from the end (-1 = last)')],
  ('<nValue> | <pND>', 'number when all indexes are given, otherwise copy of\nsub-array (e.g. row of matrix)'), '',
  ['m := nd_FromArray( { { 1, 2, 3 }, { 4, 5, 6 } } )',
   '? nd_Get( m, 2, 3 )   // --> 6', '? nd_Get( m, -1, -1 )   // --> 6',
   '? nd_ToString( nd_Get( m, 1 ) )   // --> [1, 2, 3]'], ['nd_Set()', 'nd_Slice()'])
F(C, 'nd_Set()', S, 'set element or sub-array (in place)',
  'nd_Set( <pND>, <nIdx1> [, <nIdx2>, ...], <nValue>|<pValues> ) --> pND',
  [A_ND, ('<nIdx1>, ...', '1-based indexes, negative counts from the end'),
   ('<nValue>|<pValues>', 'new value; with fewer indexes than dimensions the whole\nsub-array is filled with the number or copied from ND array\nof the same size')],
  ('<pND>', 'the same (changed) array'),
  'One of the two functions which change array in place (with nd_Fill()).',
  ['m := nd_FromArray( { { 1, 2, 3 }, { 4, 5, 6 } } )', 'nd_Set( m, 1, 1, 9 )', 'nd_Set( m, 2, 0 )',
   '? nd_ToString( m )   // --> [[9, 2, 3], [0, 0, 0]]'], ['nd_Get()', 'nd_Fill()'])
F(C, 'nd_Fill()', S, 'fill whole array with a value (in place)',
  'nd_Fill( <pND>, <nValue> ) --> pND', [A_ND, ('<nValue>', 'number')], ('<pND>', 'the same array'), '',
  ['x := nd_Zeros( 3 )', 'nd_Fill( x, 2 )', '? nd_ToString( x )   // --> [2, 2, 2]'], ['nd_Set()'])
F(C, 'nd_Slice()', S, 'part of array (ranges along axes)',
  'nd_Slice( <pND>, <xAxis1> [, <xAxis2>, ...] ) --> pND | nValue',
  [A_ND, ('<xAxis>', 'for each axis:\n  NIL - whole axis\n  <nIndex> - single position, the axis is removed\n'
          '  { [<nFrom>], [<nTo>] [, <nStep>] } - inclusive range,\n  negative positions from the end, negative step reverses\nmissing trailing axes mean whole axis')],
  ('<pND>', 'copy of selected part (number when single element remains)'),
  'Ranges are inclusive like FOR..NEXT (NumPy excludes the end).',
  ['m := nd_FromArray( { { 1, 2, 3 }, { 4, 5, 6 }, { 7, 8, 9 } } )',
   '? nd_ToString( nd_Slice( m, { 1, 2 }, { 2, 3 } ) )   // --> [[2, 3], [5, 6]]',
   '? nd_ToString( nd_Slice( m, NIL, 2 ) )   // --> [2, 5, 8]',
   '? nd_ToString( nd_Slice( nd_Range( 1, 6 ), { 1, -1, 2 } ) )   // --> [1, 3, 5]'],
  ['nd_Get()', 'nd_Take()', 'nd_Compress()'])
F(C, 'nd_Reshape()', S, 'same data with different shape',
  'nd_Reshape( <pND>, <aShape> ) --> pND',
  [A_ND, ('<aShape>', 'new dimension sizes, total size must not change; one of them\ncan be -1 (computed)')],
  ('<pND>', 'reshaped copy'), '',
  ['? nd_ToString( nd_Reshape( nd_Range( 1, 6 ), { 2, -1 } ) )   // --> [[1, 2, 3], [4, 5, 6]]'],
  ['nd_Flatten()'])
F(C, 'nd_Flatten()', S, '1D copy of array',
  'nd_Flatten( <pND> ) --> pND', [A_ND], ('<pND>', '1D array, elements row by row'), '',
  ['? nd_ToString( nd_Flatten( nd_Eye( 2 ) ) )   // --> [1, 0, 0, 1]'], ['nd_Reshape()'])
F(C, 'nd_Transpose()', S, 'transposed array',
  'nd_Transpose( <pND> ) --> pND', [A_ND], ('<pND>', 'copy with reversed order of axes'), '',
  ['? nd_ToString( nd_Transpose( nd_FromArray( { { 1, 2 }, { 3, 4 } } ) ) )   // --> [[1, 3], [2, 4]]'])
F(C, 'nd_Concat()', S, 'join two arrays along axis',
  'nd_Concat( <pND1>, <pND2> [, <nAxis>=1] ) --> pND',
  [('<pND1>, <pND2>', 'arrays with the same number of dimensions and same sizes\nexcept the joined axis'),
   ('<nAxis>', 'axis to join, default 1 (rows)')], ('<pND>', 'new array'), '',
  ['a := nd_FromArray( { { 1, 2 } } )', 'b := nd_FromArray( { { 3, 4 } } )',
   '? nd_ToString( nd_Concat( a, b ) )   // --> [[1, 2], [3, 4]]',
   '? nd_ToString( nd_Concat( a, b, 2 ) )   // --> [[1, 2, 3, 4]]'])
F(C, 'nd_Take()', S, 'elements at given positions',
  'nd_Take( <pND>, <aPositions>|<pPositions> ) --> pND',
  [A_ND, ('<aPositions>|<pPositions>', '1-based positions in flattened array, negative from the end')],
  ('<pND>', 'selected elements (shape of positions)'), 'Useful with nd_ArgSort().',
  ['? nd_ToString( nd_Take( nd_FromArray( { 10, 20, 30 } ), { 3, 1 } ) )   // --> [30, 10]'],
  ['nd_ArgSort()', 'nd_Compress()'])
F(C, 'nd_Where()', S, 'choose elements by condition',
  'nd_Where( <pCond>, <xIfTrue>, <xIfFalse> ) --> pND',
  [('<pCond>', 'ND array, non-zero means true'), ('<xIfTrue>, <xIfFalse>', 'ND arrays or numbers (broadcasting)')],
  ('<pND>', 'element from <xIfTrue> where condition is non-zero, else from <xIfFalse>'), '',
  ['x := nd_FromArray( { -1, 2, -3 } )', '? nd_ToString( nd_Where( nd_GT( x, 0 ), x, 0 ) )   // --> [0, 2, 0]'],
  ['nd_Compress()', 'nd_GT()'])
F(C, 'nd_Compress()', S, 'elements where mask is non-zero',
  'nd_Compress( <pND>, <pMask> ) --> pND',
  [A_ND, ('<pMask>', 'ND array of the same size, typically result of comparison')],
  ('<pND>', '1D array of selected elements (NumPy a[mask])'), '',
  ['x := nd_FromArray( { -1, 2, -3, 4 } )', '? nd_ToString( nd_Compress( x, nd_GT( x, 0 ) ) )   // --> [2, 4]'],
  ['nd_Where()'])

# =====================================================================
# element-wise arithmetic
# =====================================================================
C = 'arith'
S = 'Element-wise arithmetic'
BROAD = '''Operands are ND arrays or numbers. Arrays of different shapes are
combined by NumPy broadcasting rules: shapes are compared from the
last dimension, sizes must be equal or one of them 1.'''
for (n, one, ex) in [
    ('Add', 'addition', ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_ToString( nd_Add( a, 10 ) )   // --> [11, 12, 13]',
                         '? nd_ToString( nd_Add( nd_FromArray( { { 1 }, { 2 } } ), a ) )   // --> [[2, 3, 4], [3, 4, 5]]']),
    ('Sub', 'subtraction', ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_ToString( nd_Sub( 10, a ) )   // --> [9, 8, 7]']),
    ('Mul', 'multiplication (element by element, see nd_MatMul() for matrices)',
     ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_ToString( nd_Mul( a, a ) )   // --> [1, 4, 9]']),
    ('Div', 'division (x / 0 gives inf or nan, no error)',
     ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_ToString( nd_Div( a, 2 ) )   // --> [0.5, 1, 1.5]']),
    ('Power', 'power', ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_ToString( nd_Power( a, 2 ) )   // --> [1, 4, 9]',
                        '? nd_ToString( nd_Power( 2, a ) )   // --> [2, 4, 8]']),
    ('Mod', 'remainder with the sign of divisor (like NumPy and Python)',
     ['? nd_ToString( nd_Mod( nd_FromArray( { 5, -5 } ), 3 ) )   // --> [2, 1]']),
    ('Maximum', 'larger of two values', ['? nd_ToString( nd_Maximum( nd_FromArray( { 1, 2, 3 } ), 2 ) )   // --> [2, 2, 3]']),
    ('Minimum', 'smaller of two values', ['? nd_ToString( nd_Minimum( nd_FromArray( { 1, 2, 3 } ), 2 ) )   // --> [1, 2, 2]'])]:
    F(C, 'nd_%s()' % n, S, 'element-wise ' + one.split(' (')[0],
      'nd_%s( <xA>, <xB> ) --> pND' % n,
      [('<xA>, <xB>', 'ND arrays or numbers')], ('<pND>', 'new array'),
      BROAD + ('\n\n' + one[0].upper() + one[1:] if n in ('Mod', 'Div', 'Mul') else ''), ex,
      ['nd_Add()', 'nd_Sub()', 'nd_Mul()', 'nd_Div()', 'nd_Power()'] if n not in ('Add',) else ['nd_Sub()', 'nd_Mul()'],
      'Harbour % operator keeps sign of dividend: -5 % 3 is -2, nd_Mod() gives 1.' if n == 'Mod' else None)
for (n, op, ex) in [('GT', '>', '[0, 1, 1]'), ('GE', '>=', '[0, 1, 1]'), ('LT', '<', '[1, 0, 0]'),
                    ('LE', '<=', '[1, 1, 0]'), ('EQ', '==', '[0, 1, 0]'), ('NE', '!=', '[1, 0, 1]')]:
    v = '1' if n == 'GT' else '2'
    F(C, 'nd_%s()' % n, S, 'element-wise comparison ' + op,
      'nd_%s( <xA>, <xB> ) --> pND' % n,
      [('<xA>, <xB>', 'ND arrays or numbers (broadcasting)')],
      ('<pND>', '1 where <xA> %s <xB>, else 0' % op),
      'Results can be used as masks for nd_Where(), nd_Compress() or summed\nwith nd_Sum() to count matching elements.',
      ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_ToString( nd_%s( a, %s ) )   // --> %s' % (n, v, ex)],
      ['nd_Where()', 'nd_Compress()', 'nd_IsClose()'])
F(C, 'nd_Round()', S, 'round to given decimals',
  'nd_Round( <pND> [, <nDecimals>=0] ) --> pND', [A_ND, ('<nDecimals>', 'number of decimals')],
  ('<pND>', 'rounded copy'), 'Halves are rounded away from zero like Round().',
  ['? nd_ToString( nd_Round( nd_FromArray( { 2.5, -2.5, 1.234 } ) ) )   // --> [3, -3, 1]',
   '? nd_ToString( nd_Round( nd_FromArray( { 1.234 } ), 2 ) )   // --> [1.23]'], ['nd_Floor()', 'nd_Ceil()'],
  'NumPy round() rounds halves to even: 2.5 gives 2.')
F(C, 'nd_Clip()', S, 'limit values to a range',
  'nd_Clip( <pND>, <nMin>, <nMax> ) --> pND', [A_ND, ('<nMin>, <nMax>', 'limits')],
  ('<pND>', 'copy with values below <nMin> set to <nMin>, above <nMax> to <nMax>'), '',
  ['? nd_ToString( nd_Clip( nd_FromArray( { -5, 3, 50 } ), 0, 10 ) )   // --> [0, 3, 10]'])
F(C, 'nd_IsClose()', S, 'element-wise approximate equality',
  'nd_IsClose( <xA>, <xB> [, <nRTol>=1e-5] [, <nATol>=1e-8] ) --> pND',
  [('<xA>, <xB>', 'ND arrays of the same shape, or ND array and number'),
   ('<nRTol>, <nATol>', 'relative and absolute tolerance')],
  ('<pND>', '1 where |a - b| <= atol + rtol * |b|, else 0'), 'NaN is never close to anything.',
  ['? nd_ToString( nd_IsClose( nd_FromArray( { 0.1 + 0.2, 1 } ), 0.3 ) )   // --> [1, 0]'],
  ['nd_AllClose()', 'nd_ArrayEqual()'])
F(C, 'nd_AllClose()', S, 'check that two arrays are approximately equal',
  'nd_AllClose( <xA>, <xB> [, <nRTol>=1e-5] [, <nATol>=1e-8] ) --> lClose',
  [('<xA>, <xB>', 'ND arrays or ND array and number'), ('<nRTol>, <nATol>', 'relative and absolute tolerance')],
  ('<lClose>', '.T. when all elements are close, .F. also for different shapes'),
  'Use it to compare results of floating point calculations.',
  ['m := nd_FromArray( { { 4, 7 }, { 2, 6 } } )', '? nd_AllClose( nd_MatMul( m, nd_Inv( m ) ), nd_Eye( 2 ) )   // --> .T.'],
  ['nd_IsClose()', 'nd_ArrayEqual()'])
F(C, 'nd_ArrayEqual()', S, 'check that two arrays are exactly equal',
  'nd_ArrayEqual( <pA>, <pB> ) --> lEqual', [('<pA>, <pB>', 'ND arrays')],
  ('<lEqual>', '.T. when shapes are equal and all elements are equal'), 'NaN is not equal to NaN.',
  ['? nd_ArrayEqual( nd_Range( 1, 3 ), nd_FromArray( { 1, 2, 3 } ) )   // --> .T.',
   '? nd_ArrayEqual( nd_Zeros( 2 ), nd_Zeros( { 2, 1 } ) )   // --> .F.'], ['nd_AllClose()'])

# =====================================================================
# math functions
# =====================================================================
C = 'math'
S = 'Element-wise math functions'
for (n, one, inp, out) in [
    ('Sqrt', 'square root', '{ 1, 4, 9 }', '[1, 2, 3]'),
    ('Exp', 'e raised to power', '{ 0, 1 }', '[1, 2.718281828]'),
    ('Log', 'natural logarithm', '{ 1 }', '[0]'),
    ('Log10', 'base 10 logarithm', '{ 1, 10, 100 }', '[0, 1, 2]'),
    ('Log2', 'base 2 logarithm', '{ 1, 2, 8 }', '[0, 1, 3]'),
    ('Sin', 'sine (radians)', '{ 0 }', '[0]'),
    ('Cos', 'cosine (radians)', '{ 0 }', '[1]'),
    ('Tan', 'tangent (radians)', '{ 0 }', '[0]'),
    ('ArcSin', 'inverse sine', '{ 0, 1 }', '[0, 1.570796327]'),
    ('ArcCos', 'inverse cosine', '{ 1 }', '[0]'),
    ('ArcTan', 'inverse tangent', '{ 1 }', '[0.7853981634]'),
    ('Sinh', 'hyperbolic sine', '{ 0 }', '[0]'),
    ('Cosh', 'hyperbolic cosine', '{ 0 }', '[1]'),
    ('Tanh', 'hyperbolic tangent', '{ 0 }', '[0]'),
    ('Abs', 'absolute value', '{ -2, 3 }', '[2, 3]'),
    ('Floor', 'largest integer not greater', '{ -1.5, 2.5 }', '[-2, 2]'),
    ('Ceil', 'smallest integer not less', '{ -1.5, 1.2 }', '[-1, 2]'),
    ('Sign', 'sign: -1, 0 or 1', '{ -3, 0, 2 }', '[-1, 0, 1]'),
    ('Negative', 'negated value', '{ 1, -2 }', '[-1, 2]'),
    ('Square', 'square', '{ 2, -3 }', '[4, 9]'),
    ('Reciprocal', 'reciprocal 1 / x', '{ 2, 4 }', '[0.5, 0.25]'),
    ('Trunc', 'integer part (towards zero)', '{ -1.7, 1.7 }', '[-1, 1]')]:
    F(C, 'nd_%s()' % n, S, 'element-wise ' + one,
      'nd_%s( <pND> ) --> pND' % n, [A_ND], ('<pND>', 'new array'),
      'Invalid input gives NaN (e.g. square root or logarithm of negative\nnumber), no run-time error.' if n in ('Sqrt', 'Log', 'Log10', 'Log2', 'ArcSin', 'ArcCos') else '',
      ['? nd_ToString( nd_%s( nd_FromArray( %s ) ) )   // --> %s' % (n, inp, out)],
      ['nd_Round()', 'nd_Power()'] if n not in ('Round',) else [])

# =====================================================================
# reductions
# =====================================================================
C = 'reduce'
S = 'Reductions'
RED = '''Without <nAxis> the whole array is reduced to one number. With axis
the result is array with that axis removed, e.g. for matrix nAxis 1
gives result for each column, nAxis 2 for each row.'''
M_EX = 'm := nd_FromArray( { { 1, 2 }, { 3, 4 } } )'
for (n, one, ex) in [
    ('Sum', 'sum of elements', [M_EX, '? nd_Sum( m )   // --> 10', '? nd_ToString( nd_Sum( m, 1 ) )   // --> [4, 6]',
                                '? nd_ToString( nd_Sum( m, 2 ) )   // --> [3, 7]']),
    ('Prod', 'product of elements', [M_EX, '? nd_Prod( m )   // --> 24']),
    ('Mean', 'arithmetic mean', [M_EX, '? nd_Mean( m )   // --> 2.5', '? nd_ToString( nd_Mean( m, 2 ) )   // --> [1.5, 3.5]']),
    ('Min', 'smallest element (NaN if any element is NaN)', [M_EX, '? nd_Min( m )   // --> 1']),
    ('Max', 'largest element (NaN if any element is NaN)', [M_EX, '? nd_Max( m )   // --> 4', '? nd_ToString( nd_Max( m, 1 ) )   // --> [3, 4]']),
    ('ArgMin', '1-based position of smallest element', ['? nd_ArgMin( nd_FromArray( { 3, 1, 2 } ) )   // --> 2']),
    ('ArgMax', '1-based position of largest element', [M_EX, '? nd_ArgMax( m )   // --> 4', '? nd_ToString( nd_ArgMax( m, 2 ) )   // --> [2, 2]']),
    ('All', 'check that all elements are non-zero', ['? nd_All( nd_FromArray( { 1, 2 } ) )   // --> .T.']),
    ('Any', 'check that any element is non-zero', ['? nd_Any( nd_FromArray( { 0, 0 } ) )   // --> .F.']),
    ('CountNonZero', 'number of non-zero elements', ['? nd_CountNonZero( nd_FromArray( { 0, 1, 2 } ) )   // --> 2'])]:
    F(C, 'nd_%s()' % n, S, one,
      'nd_%s( <pND> [, <nAxis>] ) --> xResult' % n, [A_ND, A_AXIS],
      ('<xResult>', 'number (logical for All/Any) or ND array when axis is given'),
      RED + ('\nPositions in the whole array refer to flattened array.' if n.startswith('Arg') else ''), ex,
      ['nd_Nan' + n + '()'] if n in ('Sum', 'Prod', 'Mean', 'Min', 'Max', 'ArgMin', 'ArgMax') else ['nd_Sum()'])
for (n, one) in [('Var', 'variance'), ('Std', 'standard deviation')]:
    F(C, 'nd_%s()' % n, S, one,
      'nd_%s( <pND> [, <nAxis>] [, <nDDof>=0] ) --> xResult' % n,
      [A_ND, A_AXIS, ('<nDDof>', 'delta degrees of freedom: 0 population, 1 sample ' + one)],
      ('<xResult>', 'number or ND array when axis is given'), RED,
      ['x := nd_FromArray( { 1, 2, 3, 4 } )',
       ('? nd_Var( x )   // --> 1.25' if n == 'Var' else '? Round( nd_Std( x ), 6 )   // --> 1.118034'),
       ('? Round( nd_Var( x, NIL, 1 ), 6 )   // --> 1.666667' if n == 'Var' else '? Round( nd_Std( x, NIL, 1 ), 6 )   // --> 1.290994')],
      ['nd_Nan' + n + '()', 'nd_Mean()'])
NANX = 'x := nd_Div( nd_FromArray( { 1, 0, 3 } ), nd_FromArray( { 1, 0, 1 } ) )   // [1, nan, 3]'
for (n, res) in [('Sum', '4'), ('Prod', '3'), ('Mean', '2'), ('Min', '1'), ('Max', '3'), ('ArgMin', '1'),
                 ('ArgMax', '3'), ('Var', '1'), ('Std', '1')]:
    syn = 'nd_Nan%s( <pND> [, <nAxis>]%s ) --> xResult' % (n, ' [, <nDDof>=0]' if n in ('Var', 'Std') else '')
    F(C, 'nd_Nan%s()' % n, S, 'nd_%s() ignoring NaN values' % n, syn,
      [A_ND, A_AXIS] + ([('<nDDof>', 'delta degrees of freedom')] if n in ('Var', 'Std') else []),
      ('<xResult>', 'number or ND array when axis is given'),
      '''Same as nd_%s(), but NaN values (missing data) are skipped.%s''' % (n,
        '\nnd_NanSum() of only NaN values is 0.' if n == 'Sum' else
        '\nWhen all values are NaN the result is NIL (NaN along axis).'),
      [NANX, '? nd_Nan%s( x )   // --> %s' % (n, res)], ['nd_%s()' % n, 'nd_CountValid()', 'nd_IsNaN()'])
F(C, 'nd_CountValid()', S, 'number of values which are not NaN',
  'nd_CountValid( <pND> [, <nAxis>] ) --> xResult', [A_ND, A_AXIS], ('<xResult>', 'count, or ND array of counts'), '',
  [NANX, '? nd_CountValid( x )   // --> 2'], ['nd_IsNaN()'])
F(C, 'nd_MatMul()', S, 'matrix product',
  'nd_MatMul( <pA>, <pB> ) --> pND | nValue',
  [('<pA>, <pB>', 'vectors or matrices: (n,k) x (k,m) -> (n,m), (n,k) x (k) -> (n),\n(k) x (k,m) -> (m), (k) x (k) -> number')],
  ('<pND> | <nValue>', 'product'), 'Matrix multiplication (NumPy @ operator).',
  [M_EX, '? nd_ToString( nd_MatMul( m, m ) )   // --> [[7, 10], [15, 22]]',
   '? nd_ToString( nd_MatMul( m, nd_Ones( 2 ) ) )   // --> [3, 7]'], ['nd_Dot()', 'nd_Mul()'])
F(C, 'nd_Dot()', S, 'dot product',
  'nd_Dot( <pA>, <pB> ) --> nValue | pND', [('<pA>, <pB>', 'ND arrays')],
  ('<nValue> | <pND>', 'inner product for two vectors, otherwise as nd_MatMul()'), '',
  ['a := nd_FromArray( { 1, 2, 3 } )', '? nd_Dot( a, a )   // --> 14'], ['nd_MatMul()', 'nd_Outer()'])
F(C, 'nd_Outer()', S, 'outer product',
  'nd_Outer( <pA>, <pB> ) --> pND', [('<pA>, <pB>', 'ND arrays (flattened)')],
  ('<pND>', 'matrix r[i,j] = a[i] * b[j]'), '',
  ['? nd_ToString( nd_Outer( nd_FromArray( { 1, 2 } ), nd_FromArray( { 1, 2, 3 } ) ) )   // --> [[1, 2, 3], [2, 4, 6]]'],
  ['nd_Dot()'])

# =====================================================================
# linear algebra
# =====================================================================
C = 'linalg'
S = 'Linear algebra'
LA = 'Singular or not converging problems raise run-time error EG_NUMERR (subcode 3014).'
SQ = ('<pMatrix>', 'square matrix (2D ND array)')
F(C, 'nd_Det()', S, 'determinant', 'nd_Det( <pMatrix> ) --> nDet', [SQ], ('<nDet>', 'determinant'),
  'Computed by LU decomposition with partial pivoting.',
  ['? Round( nd_Det( nd_FromArray( { { 4, 3 }, { 6, 3 } } ) ), 10 )   // --> -6'], ['nd_Inv()', 'nd_LU()'])
F(C, 'nd_Solve()', S, 'solve linear equations A x = B',
  'nd_Solve( <pA>, <pB> ) --> pX', [('<pA>', 'square coefficient matrix'), ('<pB>', 'right side vector or matrix')],
  ('<pX>', 'solution'), LA,
  ['a := nd_FromArray( { { 4, 3 }, { 6, 3 } } )   // 4x + 3y = 10, 6x + 3y = 12',
   '? nd_AllClose( nd_Solve( a, nd_FromArray( { 10, 12 } ) ), nd_FromArray( { 1, 2 } ) )   // --> .T.'],
  ['nd_Inv()', 'nd_LstSq()'])
F(C, 'nd_Inv()', S, 'inverse matrix', 'nd_Inv( <pMatrix> ) --> pInverse', [SQ], ('<pInverse>', 'inverse matrix'), LA,
  ['a := nd_FromArray( { { 4, 7 }, { 2, 6 } } )',
   '? nd_AllClose( nd_Inv( a ), nd_FromArray( { { 0.6, -0.7 }, { -0.2, 0.4 } } ) )   // --> .T.'],
  ['nd_Solve()', 'nd_Pinv()', 'nd_Det()'])
F(C, 'nd_MatrixPower()', S, 'integer power of square matrix',
  'nd_MatrixPower( <pMatrix>, <nPower> ) --> pND', [SQ, ('<nPower>', 'integer; 0 gives identity, negative uses inverse')],
  ('<pND>', 'matrix power'), '',
  ['? nd_ToString( nd_MatrixPower( nd_FromArray( { { 1, 1 }, { 1, 0 } } ), 5 ) )   // --> [[8, 5], [5, 3]]'],
  ['nd_MatMul()'])
F(C, 'nd_LU()', S, 'LU decomposition', 'nd_LU( <pMatrix> ) --> { pP, pL, pU }', [SQ],
  ('{ <pP>, <pL>, <pU> }', 'permutation, unit lower and upper triangular matrix,\nA = P @ L @ U'), '',
  ['a := nd_FromArray( { { 4, 3 }, { 6, 3 } } )', 'r := nd_LU( a )',
   '? nd_AllClose( nd_MatMul( nd_MatMul( r[ 1 ], r[ 2 ] ), r[ 3 ] ), a )   // --> .T.'], ['nd_Det()', 'nd_Solve()'])
F(C, 'nd_Cholesky()', S, 'Cholesky decomposition',
  'nd_Cholesky( <pMatrix> ) --> pL', [('<pMatrix>', 'symmetric positive definite matrix')],
  ('<pL>', 'lower triangular matrix with A = L @ L^T'), LA,
  ['l := nd_Cholesky( nd_FromArray( { { 4, 2 }, { 2, 3 } } ) )',
   '? nd_ToString( l )   // --> [[2, 0], [1, 1.414213562]]'], ['nd_LU()', 'nd_QR()'])
F(C, 'nd_QR()', S, 'QR decomposition',
  'nd_QR( <pMatrix> ) --> { pQ, pR }', [('<pMatrix>', 'matrix m x n')],
  ('{ <pQ>, <pR> }', 'Q (m x k) with orthonormal columns and upper triangular\nR (k x n), k = min(m,n), A = Q @ R (reduced form)'),
  'Householder reflections.',
  ['a := nd_FromArray( { { 1, 2 }, { 3, 4 }, { 5, 6 } } )', 'r := nd_QR( a )',
   '? nd_AllClose( nd_MatMul( r[ 1 ], r[ 2 ] ), a )   // --> .T.',
   '? nd_AllClose( nd_MatMul( nd_Transpose( r[ 1 ] ), r[ 1 ] ), nd_Eye( 2 ) )   // --> .T.'], ['nd_LstSq()'])
F(C, 'nd_EigH()', S, 'eigenvalues and eigenvectors of symmetric matrix',
  'nd_EigH( <pMatrix> ) --> { pValues, pVectors }', [('<pMatrix>', 'symmetric matrix (only lower triangle is used)')],
  ('{ <pValues>, <pVectors> }', 'eigenvalues ascending, eigenvectors as columns'),
  'Jacobi method, A @ v = w * v.',
  ['s := nd_FromArray( { { 2, 1 }, { 1, 2 } } )', 'r := nd_EigH( s )',
   '? nd_AllClose( r[ 1 ], nd_FromArray( { 1, 3 } ) )   // --> .T.',
   '? nd_AllClose( nd_MatMul( s, r[ 2 ] ), nd_Mul( r[ 2 ], r[ 1 ] ) )   // --> .T.'], ['nd_EigValsH()', 'nd_Eig()'])
F(C, 'nd_EigValsH()', S, 'eigenvalues of symmetric matrix',
  'nd_EigValsH( <pMatrix> ) --> pValues', [('<pMatrix>', 'symmetric matrix')], ('<pValues>', 'eigenvalues ascending'), '',
  ['? nd_AllClose( nd_EigValsH( nd_FromArray( { { 2, 1 }, { 1, 2 } } ) ), nd_FromArray( { 1, 3 } ) )   // --> .T.'],
  ['nd_EigH()'])
F(C, 'nd_Eig()', S, 'eigenvalues and eigenvectors of any square matrix',
  'nd_Eig( <pMatrix> ) --> { pWRe, pWIm, pVRe, pVIm }', [SQ],
  ('{ <pWRe>, <pWIm>, <pVRe>, <pVIm> }', 'eigenvalues w = WRe + i*WIm and eigenvectors (unit\nlength columns) V = VRe + i*VIm'),
  '''Complex values are returned as pairs of real arrays (real and imaginary
part). Complex eigenvalues come in conjugate pairs, the one with positive
imaginary part first. Hessenberg reduction and shifted QR algorithm.
''' + LA,
  ['r := nd_Eig( nd_FromArray( { { 0, -1 }, { 1, 0 } } ) )   // rotation by 90 degrees',
   '? nd_ToString( r[ 1 ] )   // --> [0, 0]', '? nd_ToString( r[ 2 ] )   // --> [1, -1]'],
  ['nd_EigVals()', 'nd_EigH()', 'nd_Roots()'])
F(C, 'nd_EigVals()', S, 'eigenvalues of any square matrix',
  'nd_EigVals( <pMatrix> ) --> { pWRe, pWIm }', [SQ], ('{ <pWRe>, <pWIm> }', 'real and imaginary parts of eigenvalues'), '',
  ['r := nd_EigVals( nd_FromArray( { { 2, 0 }, { 0, 3 } } ) )', '? nd_ToString( r[ 1 ] )   // --> [2, 3]'], ['nd_Eig()'])
F(C, 'nd_SVD()', S, 'singular value decomposition',
  'nd_SVD( <pMatrix> ) --> { pU, pS, pVt }', [('<pMatrix>', 'matrix m x n')],
  ('{ <pU>, <pS>, <pVt> }', 'A = U @ diag(S) @ Vt, singular values descending\n(reduced form, NumPy full_matrices=False)'),
  'One-sided Jacobi method.',
  ['a := nd_FromArray( { { 3, 0 }, { 0, 4 } } )', 'r := nd_SVD( a )',
   '? nd_ToString( r[ 2 ] )   // --> [4, 3]',
   '? nd_AllClose( nd_MatMul( nd_Mul( r[ 1 ], r[ 2 ] ), r[ 3 ] ), a )   // --> .T.'], ['nd_Pinv()', 'nd_MatrixRank()'])
F(C, 'nd_MatrixRank()', S, 'rank of matrix',
  'nd_MatrixRank( <pMatrix> [, <nTol>] ) --> nRank', [('<pMatrix>', 'matrix'), ('<nTol>', 'singular values below are treated as zero')],
  ('<nRank>', 'number of linearly independent rows/columns'), '',
  ['? nd_MatrixRank( nd_FromArray( { { 1, 2 }, { 2, 4 } } ) )   // --> 1'], ['nd_SVD()'])
F(C, 'nd_Cond()', S, 'condition number', 'nd_Cond( <pMatrix> ) --> nCond', [('<pMatrix>', 'matrix')],
  ('<nCond>', 'largest / smallest singular value; large value means results\nof nd_Solve() are sensitive to rounding'), '',
  ['? Round( nd_Cond( nd_Eye( 3 ) ), 10 )   // --> 1'], ['nd_SVD()'])
F(C, 'nd_Pinv()', S, 'pseudo-inverse', 'nd_Pinv( <pMatrix> [, <nRCond>=1e-15] ) --> pND',
  [('<pMatrix>', 'any matrix m x n'), ('<nRCond>', 'relative cutoff for small singular values')],
  ('<pND>', 'Moore-Penrose pseudo-inverse (n x m)'), '',
  ['a := nd_FromArray( { { 1, 2 }, { 3, 4 }, { 5, 6 } } )',
   '? nd_AllClose( nd_MatMul( nd_MatMul( a, nd_Pinv( a ) ), a ), a )   // --> .T.'], ['nd_Inv()', 'nd_LstSq()'])
F(C, 'nd_LstSq()', S, 'least squares solution',
  'nd_LstSq( <pA>, <pB> [, <nRCond>] ) --> pX', [('<pA>', 'matrix m x n'), ('<pB>', 'vector (m) or matrix (m x k)')],
  ('<pX>', 'x minimizing ||A x - B||'), 'Only the solution is returned (NumPy returns also residuals, rank...).',
  ['a := nd_FromArray( { { 0, 1 }, { 1, 1 }, { 2, 1 } } )   // points of line y = 2x + 1',
   '? nd_AllClose( nd_LstSq( a, nd_FromArray( { 1, 3, 5 } ) ), nd_FromArray( { 2, 1 } ) )   // --> .T.'],
  ['nd_PolyFit()', 'nd_Pinv()'])
F(C, 'nd_Norm()', S, 'vector or matrix norm', 'nd_Norm( <pND> [, <xOrd>] ) --> nNorm',
  [A_ND, ('<xOrd>', 'vector: default 2 (length), <nP> p-norm, "inf" max |x|,\n"-inf" min |x|; matrix: default "fro" (Frobenius), 1 max\ncolumn sum, "inf" max row sum, 2 largest singular value,\n"nuc" sum of singular values')],
  ('<nNorm>', 'norm'), '',
  ['v := nd_FromArray( { 3, -4 } )', '? nd_Norm( v )   // --> 5', '? nd_Norm( v, 1 )   // --> 7', '? nd_Norm( v, "inf" )   // --> 4'])
F(C, 'nd_Trace()', S, 'sum of diagonal', 'nd_Trace( <pMatrix> ) --> nTrace', [('<pMatrix>', 'matrix')], ('<nTrace>', 'sum'), '',
  [M_EX, '? nd_Trace( m )   // --> 5'], ['nd_Diag()'])
F(C, 'nd_Diag()', S, 'diagonal matrix or diagonal of matrix',
  'nd_Diag( <pVector> ) --> pMatrix\nnd_Diag( <pMatrix> ) --> pVector', [('<pVector>|<pMatrix>', '1D or 2D array')],
  ('<pMatrix>|<pVector>', 'square matrix with vector on diagonal, or diagonal of matrix'), '',
  ['? nd_ToString( nd_Diag( nd_FromArray( { 1, 2 } ) ) )   // --> [[1, 0], [0, 2]]',
   M_EX, '? nd_ToString( nd_Diag( m ) )   // --> [1, 4]'], ['nd_Eye()', 'nd_Trace()'])
for (n, one, r1, r2) in [('Triu', 'upper triangle', '[[1, 2], [0, 4]]', '[[0, 2], [0, 0]]'),
                         ('Tril', 'lower triangle', '[[1, 0], [3, 4]]', '[[0, 0], [3, 0]]')]:
    F(C, 'nd_%s()' % n, S, one + ' of matrix', 'nd_%s( <pMatrix> [, <nK>=0] ) --> pND' % n,
      [('<pMatrix>', 'matrix'), ('<nK>', 'diagonal: 0 main, positive above, negative below')],
      ('<pND>', 'copy with elements %s the k-th diagonal set to zero' % ('below' if n == 'Triu' else 'above')), '',
      [M_EX, '? nd_ToString( nd_%s( m ) )   // --> %s' % (n, r1),
       '? nd_ToString( nd_%s( m, %s ) )   // --> %s' % (n, '1' if n == 'Triu' else '-1', r2)],
      ['nd_Triu()' if n == 'Tril' else 'nd_Tril()'])

# =====================================================================
# sorting and statistics
# =====================================================================
C = 'stats'
S = 'Sorting and statistics'
F(C, 'nd_Sort()', S, 'sorted copy', 'nd_Sort( <pND> [, <nAxis>=-1] ) --> pND',
  [A_ND, ('<nAxis>', 'axis to sort along, default last axis (rows of matrix)')],
  ('<pND>', 'sorted copy, NaN values last'), 'Introsort, O(n log n) also for worst case data.',
  ['? nd_ToString( nd_Sort( nd_FromArray( { 3, 1, 2 } ) ) )   // --> [1, 2, 3]',
   'm := nd_FromArray( { { 1, 5, 3 }, { 4, 2, 6 } } )',
   '? nd_ToString( nd_Sort( m ) )   // --> [[1, 3, 5], [2, 4, 6]]',
   '? nd_ToString( nd_Sort( m, 1 ) )   // --> [[1, 2, 3], [4, 5, 6]]'], ['nd_ArgSort()', 'nd_Unique()'])
F(C, 'nd_ArgSort()', S, 'positions which sort the array', 'nd_ArgSort( <pND> [, <nAxis>=-1] ) --> pND',
  [A_ND, ('<nAxis>', 'axis, default last')], ('<pND>', '1-based positions'),
  'Stable: equal values keep their order. NaN values last.',
  ['x := nd_FromArray( { 30, 10, 20 } )', '? nd_ToString( nd_ArgSort( x ) )   // --> [2, 3, 1]',
   '? nd_ToString( nd_Take( x, nd_ArgSort( x ) ) )   // --> [10, 20, 30]'], ['nd_Sort()', 'nd_Take()'])
F(C, 'nd_SearchSorted()', S, 'insert positions in sorted array',
  'nd_SearchSorted( <pSorted>, <nValue>|<pValues> [, <cSide>="left"] ) --> nPos | pND',
  [('<pSorted>', 'sorted 1D array'), ('<nValue>|<pValues>', 'value(s) to find'),
   ('<cSide>', '"left" - position before equal values, "right" - after them')],
  ('<nPos>', '1-based position where value should be inserted to keep order'), '',
  ['s := nd_FromArray( { 1, 2, 2, 3 } )', '? nd_SearchSorted( s, 2 )   // --> 2',
   '? nd_SearchSorted( s, 2, "right" )   // --> 4'], ['nd_Digitize()'])
F(C, 'nd_Unique()', S, 'sorted unique values',
  'nd_Unique( <pND> [, <lCounts>=.F.] ) --> pUnique | { pUnique, pCounts }',
  [A_ND, ('<lCounts>', 'also return number of occurrences')], ('<pUnique>', 'sorted 1D array of distinct values'), '',
  ['x := nd_FromArray( { 3, 1, 3, 2, 3 } )', '? nd_ToString( nd_Unique( x ) )   // --> [1, 2, 3]',
   '? nd_ToString( nd_Unique( x, .T. )[ 2 ] )   // --> [1, 1, 3]'], ['nd_Bincount()'])
for (n, one, r, rn) in [('CumSum', 'cumulative sum', '[1, 3, 6, 10]', '[1, 1, 4]'),
                        ('CumProd', 'cumulative product', '[1, 2, 6, 24]', '[1, 1, 3]')]:
    F(C, 'nd_%s()' % n, S, one, 'nd_%s( <pND> [, <nAxis>] ) --> pND' % n,
      [A_ND, ('<nAxis>', 'axis, without it the flattened array is used')], ('<pND>', 'running %s' % one.split()[1]), '',
      ['? nd_ToString( nd_%s( nd_FromArray( { 1, 2, 3, 4 } ) ) )   // --> %s' % (n, r)], ['nd_Nan%s()' % n, 'nd_Diff()'])
    F(C, 'nd_Nan%s()' % n, S, one + ' ignoring NaN', 'nd_Nan%s( <pND> [, <nAxis>] ) --> pND' % n,
      [A_ND, ('<nAxis>', 'axis, without it the flattened array is used')], ('<pND>', 'NaN treated as %s' % ('0' if n == 'CumSum' else '1')), '',
      [NANX, '? nd_ToString( nd_Nan%s( x ) )   // --> %s' % (n, rn)], ['nd_%s()' % n])
F(C, 'nd_Diff()', S, 'differences of neighbours', 'nd_Diff( <pND> [, <nTimes>=1] [, <nAxis>=-1] ) --> pND',
  [A_ND, ('<nTimes>', 'how many times to apply'), ('<nAxis>', 'axis, default last')],
  ('<pND>', 'a[i+1] - a[i], axis is shorter by <nTimes>'), '',
  ['x := nd_FromArray( { 1, 4, 9, 16 } )', '? nd_ToString( nd_Diff( x ) )   // --> [3, 5, 7]',
   '? nd_ToString( nd_Diff( x, 2 ) )   // --> [2, 2]'], ['nd_CumSum()'])
QDESC = '''Linear interpolation between neighbouring values (NumPy default).
Without axis the whole array is used. Result is NaN when data contains
NaN (use nd_Nan* variant to ignore them). Uses selection, faster than
full sorting.'''
F(C, 'nd_Median()', S, 'median', 'nd_Median( <pND> [, <nAxis>] ) --> nMedian | pND', [A_ND, A_AXIS],
  ('<nMedian>', 'middle value (mean of two middle values for even count)'), QDESC,
  ['? nd_Median( nd_FromArray( { 3, 1, 4, 1, 5 } ) )   // --> 3', '? nd_Median( nd_Range( 1, 4 ) )   // --> 2.5'],
  ['nd_Percentile()', 'nd_NanMedian()'])
F(C, 'nd_Percentile()', S, 'percentiles', 'nd_Percentile( <pND>, <xQ> [, <nAxis>] ) --> nValue | pND',
  [A_ND, ('<xQ>', 'percentile 0..100, or array / ND array of them'), A_AXIS],
  ('<nValue> | <pND>', 'number for single q without axis, otherwise ND array (with\naxis and several q a leading axis is added)'), QDESC,
  ['t := nd_Range( 1, 10 )', '? nd_Percentile( t, 25 )   // --> 3.25',
   '? nd_ToString( nd_Percentile( t, { 25, 50, 75 } ) )   // --> [3.25, 5.5, 7.75]'],
  ['nd_Quantile()', 'nd_Median()', 'nd_NanPercentile()'])
F(C, 'nd_Quantile()', S, 'quantiles', 'nd_Quantile( <pND>, <xQ> [, <nAxis>] ) --> nValue | pND',
  [A_ND, ('<xQ>', 'quantile 0..1, or array / ND array of them'), A_AXIS], ('<nValue> | <pND>', 'as nd_Percentile()'),
  'Same as nd_Percentile() with q / 100.',
  ['? nd_Quantile( nd_Range( 1, 10 ), 0.5 )   // --> 5.5'], ['nd_Percentile()'])
for (n, base, res) in [('Median', 'nd_Median()', '2'), ('Percentile', 'nd_Percentile()', '2'), ('Quantile', 'nd_Quantile()', '3')]:
    arg = '' if n == 'Median' else (', 50' if n == 'Percentile' else ', 1')
    F(C, 'nd_Nan%s()' % n, S, base + ' ignoring NaN values',
      'nd_Nan%s( <pND>%s [, <nAxis>] ) --> xResult' % (n, '' if n == 'Median' else ', <xQ>'),
      [A_ND] + ([] if n == 'Median' else [('<xQ>', 'as in ' + base)]) + [A_AXIS], ('<xResult>', 'as ' + base), '',
      [NANX, '? nd_Nan%s( x%s )   // --> %s' % (n, arg, res)], [base])
F(C, 'nd_Ptp()', S, 'range (max - min)', 'nd_Ptp( <pND> [, <nAxis>] ) --> nRange | pND', [A_ND, A_AXIS],
  ('<nRange>', 'largest minus smallest value ("peak to peak")'), '',
  ['? nd_Ptp( nd_FromArray( { 3, 1, 4 } ) )   // --> 3'], ['nd_Min()', 'nd_Max()'])
F(C, 'nd_Histogram()', S, 'histogram',
  'nd_Histogram( <pND> [, <nBins>=10|<pEdges>] [, { <nMin>, <nMax> }] ) --> { pCounts, pEdges }',
  [A_ND, ('<nBins>|<pEdges>', 'number of equal bins or increasing bin edges'),
   ('{ <nMin>, <nMax> }', 'range, default min and max of data')],
  ('{ <pCounts>, <pEdges> }', 'counts in bins [e1,e2), [e2,e3) ... last bin includes\nright edge, and the bin edges'),
  'Values outside the range and NaN are ignored.',
  ['r := nd_Histogram( nd_FromArray( { 1, 2, 2, 3, 3, 3, 4 } ), 3 )',
   '? nd_ToString( r[ 1 ] )   // --> [1, 2, 4]', '? nd_ToString( r[ 2 ] )   // --> [1, 2, 3, 4]'],
  ['nd_Digitize()', 'nd_Bincount()'])
F(C, 'nd_Digitize()', S, 'bin number of each value', 'nd_Digitize( <pND>, <pEdges> ) --> pND',
  [A_ND, ('<pEdges>', 'increasing 1D array of bin edges')],
  ('<pND>', 'i such that edges[i-1] <= x < edges[i]: 1 below first edge,\nlen(edges)+1 at or above the last'), 'NumPy digitize() shifted to 1-based numbers.',
  ['? nd_ToString( nd_Digitize( nd_FromArray( { 0.5, 1, 2.5, 4 } ), nd_FromArray( { 1, 2, 3 } ) ) )   // --> [1, 2, 3, 4]'],
  ['nd_Histogram()', 'nd_SearchSorted()'])
F(C, 'nd_Bincount()', S, 'count of each non-negative integer', 'nd_Bincount( <pND> [, <nMinLength>] ) --> pND',
  [('<pND>', 'non-negative integer values'), ('<nMinLength>', 'minimum length of result')],
  ('<pND>', 'result[v+1] = how many times value v occurs'), '',
  ['? nd_ToString( nd_Bincount( nd_FromArray( { 0, 1, 1, 3 } ) ) )   // --> [1, 2, 0, 1]'], ['nd_Unique()'])
F(C, 'nd_Cov()', S, 'covariance', 'nd_Cov( <pX> [, <pY>] [, <nDDof>=1] ) --> pCov | nVariance',
  [('<pX>', '1D array (one variable) or matrix with variables in rows and\nobservations in columns'),
   ('<pY>', 'additional variables'), ('<nDDof>', 'delta degrees of freedom, default 1 (sample)')],
  ('<pCov>', 'covariance matrix, number for single variable'), '',
  ['x := nd_FromArray( { 1, 2, 3, 4 } )', '? Round( nd_Cov( x ), 6 )   // --> 1.666667',
   '? nd_AllClose( nd_Cov( x, nd_Mul( x, 2 ) ), nd_Mul( nd_FromArray( { { 1, 2 }, { 2, 4 } } ), 5 / 3 ) )   // --> .T.'],
  ['nd_Corrcoef()', 'nd_Var()'])
F(C, 'nd_Corrcoef()', S, 'correlation coefficients', 'nd_Corrcoef( <pX> [, <pY>] ) --> pCorr',
  [('<pX>', 'variables in rows (as nd_Cov())'), ('<pY>', 'additional variables')],
  ('<pCorr>', 'Pearson correlation coefficients -1..1'), '',
  ['x := nd_FromArray( { 1, 2, 3, 4 } )',
   '? nd_ToString( nd_Corrcoef( x, nd_FromArray( { 4, 3, 2, 1 } ) ) )   // --> [[1, -1], [-1, 1]]'], ['nd_Cov()'])
F(C, 'nd_Average()', S, 'weighted average', 'nd_Average( <pND> [, <pWeights>] [, <nAxis>] ) --> nAvg | pND',
  [A_ND, ('<pWeights>', 'weights, size of the array or of the axis'), A_AXIS],
  ('<nAvg>', 'weighted average, without weights same as nd_Mean()'), '',
  ['? nd_Average( nd_FromArray( { 1, 2, 3 } ), nd_FromArray( { 3, 1, 0 } ) )   // --> 1.25'], ['nd_Mean()'])
INFX = 'x := nd_Div( nd_FromArray( { 1, 1, 0 } ), nd_FromArray( { 1, 0, 0 } ) )   // [1, inf, nan]'
for (n, one, r) in [('IsNaN', 'NaN', '[0, 0, 1]'), ('IsInf', 'infinity', '[0, 1, 0]'), ('IsFinite', 'finite number', '[1, 0, 0]')]:
    F(C, 'nd_%s()' % n, S, 'test for ' + one, 'nd_%s( <pND>|<nValue> ) --> pND | lResult' % n,
      [('<pND>|<nValue>', 'ND array or number')], ('<pND> | <lResult>', '1/0 for each element, logical for number'), '',
      [INFX, '? nd_ToString( nd_%s( x ) )   // --> %s' % (n, r)] + (['? nd_IsNaN( 5 )   // --> .F.'] if n == 'IsNaN' else []),
      ['nd_NanToNum()', 'nd_IsNaN()' if n != 'IsNaN' else 'nd_IsInf()'])
F(C, 'nd_NanToNum()', S, 'replace NaN and infinity by numbers',
  'nd_NanToNum( <pND> [, <nNan>=0] [, <nPosInf>] [, <nNegInf>] ) --> pND',
  [A_ND, ('<nNan>', 'value for NaN'), ('<nPosInf>, <nNegInf>', 'values for infinities, default largest\npositive and negative number')],
  ('<pND>', 'copy without NaN and infinities'), '',
  [INFX, '? nd_ToString( nd_NanToNum( x, -1, 999 ) )   // --> [1, 999, -1]'], ['nd_IsNaN()'])

# =====================================================================
# random
# =====================================================================
C = 'random'
S = 'Random numbers'
RSH = ('<xShape>', 'NIL - single number is returned, <nLen> or <aShape> - ND array')
RDESC = '''Generator xoshiro256** (the same family as current NumPy), each thread
has its own state. Use nd_Seed() for repeatable results. Not suitable
for cryptography.'''
F(C, 'nd_Seed()', S, 'initialize random generator', 'nd_Seed( [<nSeed>] ) --> NIL',
  [('<nSeed>', 'integer seed for repeatable sequence; without it new random\nstart from time')], None, RDESC,
  ['nd_Seed( 42 )', 'a := nd_Rand( 3 )', 'nd_Seed( 42 )', '? nd_ArrayEqual( a, nd_Rand( 3 ) )   // --> .T.'], ['nd_Rand()'])
F(C, 'nd_Rand()', S, 'uniform random numbers in [0, 1)', 'nd_Rand( [<xShape>] ) --> nValue | pND', [RSH],
  ('<nValue> | <pND>', 'random number(s)'), RDESC,
  ['? hb_ValToExp( nd_Shape( nd_Rand( { 2, 3 } ) ) )   // --> "{2, 3}"', 'x := nd_Rand( 1000 )',
   '? nd_Min( x ) >= 0 .AND. nd_Max( x ) < 1   // --> .T.'], ['nd_Uniform()', 'nd_Seed()'])
F(C, 'nd_Uniform()', S, 'uniform random numbers in [low, high)', 'nd_Uniform( <nLow>, <nHigh> [, <xShape>] ) --> nValue | pND',
  [('<nLow>, <nHigh>', 'range'), RSH], ('<nValue> | <pND>', 'random number(s)'), '',
  ['x := nd_Uniform( 10, 20, 1000 )', '? nd_Min( x ) >= 10 .AND. nd_Max( x ) < 20   // --> .T.'], ['nd_Rand()'])
F(C, 'nd_RandInt()', S, 'random integers, both ends included', 'nd_RandInt( <nLow>, <nHigh> [, <xShape>] ) --> nValue | pND',
  [('<nLow>, <nHigh>', 'range, both included (like hb_RandomInt())'), RSH], ('<nValue> | <pND>', 'random integer(s)'),
  'Unbiased for any range.',
  ['x := nd_RandInt( 1, 6, 1000 )   // dice', '? nd_Min( x ) == 1 .AND. nd_Max( x ) == 6   // --> .T.'],
  ['nd_Choice()'], 'NumPy randint( low, high ) excludes high.')
F(C, 'nd_RandN()', S, 'standard normal random numbers', 'nd_RandN( [<xShape>] ) --> nValue | pND', [RSH],
  ('<nValue> | <pND>', 'numbers with mean 0 and standard deviation 1'), '',
  ['x := nd_RandN( 100000 )', '? Abs( nd_Mean( x ) ) < 0.02 .AND. Abs( nd_Std( x ) - 1 ) < 0.02   // --> .T.'], ['nd_Normal()'])
F(C, 'nd_Normal()', S, 'normal (Gaussian) random numbers', 'nd_Normal( <nMean>, <nStd> [, <xShape>] ) --> nValue | pND',
  [('<nMean>', 'mean'), ('<nStd>', 'standard deviation'), RSH], ('<nValue> | <pND>', 'random number(s)'), '',
  ['x := nd_Normal( 10, 2, 100000 )', '? Abs( nd_Mean( x ) - 10 ) < 0.05   // --> .T.'], ['nd_RandN()', 'nd_LogNormal()'])
F(C, 'nd_LogNormal()', S, 'log-normal random numbers', 'nd_LogNormal( <nMean>, <nSigma> [, <xShape>] ) --> nValue | pND',
  [('<nMean>, <nSigma>', 'mean and standard deviation of underlying normal distribution'), RSH],
  ('<nValue> | <pND>', 'Exp() of normal random numbers'), '',
  ['? nd_Min( nd_LogNormal( 0, 1, 1000 ) ) > 0   // --> .T.'], ['nd_Normal()'])
F(C, 'nd_Exponential()', S, 'exponential random numbers', 'nd_Exponential( [<nScale>=1] [, <xShape>] ) --> nValue | pND',
  [('<nScale>', 'mean value (1 / rate)'), RSH], ('<nValue> | <pND>', 'random number(s), e.g. waiting times'), '',
  ['x := nd_Exponential( 3, 100000 )', '? Abs( nd_Mean( x ) - 3 ) < 0.1   // --> .T.'], ['nd_Gamma()', 'nd_Poisson()'])
F(C, 'nd_Gamma()', S, 'gamma random numbers', 'nd_Gamma( <nShape> [, <nScale>=1] [, <xShape>] ) --> nValue | pND',
  [('<nShape>, <nScale>', 'distribution parameters k and theta'), RSH], ('<nValue> | <pND>', 'random number(s), mean k * theta'), '',
  ['x := nd_Gamma( 2, 3, 100000 )', '? Abs( nd_Mean( x ) - 6 ) < 0.15   // --> .T.'], ['nd_Beta()', 'nd_ChiSquare()'])
F(C, 'nd_Beta()', S, 'beta random numbers', 'nd_Beta( <nA>, <nB> [, <xShape>] ) --> nValue | pND',
  [('<nA>, <nB>', 'positive parameters'), RSH], ('<nValue> | <pND>', 'random number(s) in (0, 1), mean a / (a + b)'), '',
  ['x := nd_Beta( 2, 5, 1000 )', '? nd_Min( x ) > 0 .AND. nd_Max( x ) < 1   // --> .T.'], ['nd_Gamma()'])
F(C, 'nd_ChiSquare()', S, 'chi-square random numbers', 'nd_ChiSquare( <nDF> [, <xShape>] ) --> nValue | pND',
  [('<nDF>', 'degrees of freedom'), RSH], ('<nValue> | <pND>', 'random number(s), mean <nDF>'), '',
  ['x := nd_ChiSquare( 4, 100000 )', '? Abs( nd_Mean( x ) - 4 ) < 0.1   // --> .T.'], ['nd_Gamma()'])
F(C, 'nd_Poisson()', S, 'Poisson random counts', 'nd_Poisson( <nLambda> [, <xShape>] ) --> nValue | pND',
  [('<nLambda>', 'expected number of events'), RSH], ('<nValue> | <pND>', 'non-negative integer(s)'), '',
  ['x := nd_Poisson( 3, 100000 )', '? Abs( nd_Mean( x ) - 3 ) < 0.05   // --> .T.'], ['nd_Binomial()', 'nd_Exponential()'])
F(C, 'nd_Binomial()', S, 'binomial random counts', 'nd_Binomial( <nTrials>, <nProbability> [, <xShape>] ) --> nValue | pND',
  [('<nTrials>', 'number of trials'), ('<nProbability>', 'success probability 0..1'), RSH],
  ('<nValue> | <pND>', 'number(s) of successes'), '',
  ['x := nd_Binomial( 10, 0.5, 1000 )', '? nd_Min( x ) >= 0 .AND. nd_Max( x ) <= 10   // --> .T.'], ['nd_Poisson()'])
F(C, 'nd_Permutation()', S, 'random permutation', 'nd_Permutation( <nCount>|<pND> ) --> pND',
  [('<nCount>|<pND>', 'number n (permutation of 1..n) or ND array (rows are shuffled)')],
  ('<pND>', 'shuffled copy'), '',
  ['? nd_ToString( nd_Sort( nd_Permutation( 5 ) ) )   // --> [1, 2, 3, 4, 5]'], ['nd_Shuffle()', 'nd_Choice()'])
F(C, 'nd_Shuffle()', S, 'shuffled copy of array', 'nd_Shuffle( <pND> ) --> pND', [A_ND], ('<pND>', 'copy with rows in random order'),
  'Same as nd_Permutation( <pND> ).',
  ['? nd_ToString( nd_Sort( nd_Shuffle( nd_FromArray( { 5, 1, 5, 2 } ) ) ) )   // --> [1, 2, 5, 5]'], ['nd_Permutation()'],
  'NumPy shuffle() changes the array in place, nd_Shuffle() returns a copy.')
F(C, 'nd_Choice()', S, 'random sample', 'nd_Choice( <pND>|<nCount> [, <xShape>] [, <lReplace>=.T.] [, <pProbabilities>] ) --> nValue | pND',
  [('<pND>|<nCount>', '1D array of values, or number n (values 1..n)'), RSH,
   ('<lReplace>', '.F. - every value at most once'), ('<pProbabilities>', 'relative weights of values')],
  ('<nValue> | <pND>', 'sampled value(s)'), '',
  ['? nd_ToString( nd_Sort( nd_Choice( 5, 5, .F. ) ) )   // --> [1, 2, 3, 4, 5]',
   '? nd_ToString( nd_Unique( nd_Choice( nd_FromArray( { 10, 20 } ), 100, NIL, nd_FromArray( { 0, 1 } ) ) ) )   // --> [20]'],
  ['nd_Permutation()', 'nd_RandInt()'])

# =====================================================================
# text input / output
# =====================================================================
C = 'io'
S = 'Text (CSV) input and output'
RDARGS = [('<cDelim>', 'one character field separator, default ","; " " means any\nrun of spaces and tabs'),
          ('<nSkipRows>', 'number of lines to skip at the beginning (header)'),
          ('<aUseCols>', '1-based column numbers to read, negative from the end'),
          ('<cDecimal>', 'decimal separator, "," for files like "1,5;2,25"'),
          ('@<aHeader>', 'by reference: receives fields of the last skipped line\n(column names)')]
RDDESC = '''Empty lines and lines starting with # are ignored, "quoted" fields and
UTF-8 BOM are supported. Empty or non-numeric fields become NaN
(missing values) - see nd_NanMean(), nd_NanToNum(). Lines with
different number of columns raise run-time error. Numbers are
converted exactly (also scientific notation).'''
F(C, 'nd_FromText()', S, 'parse CSV text', 'nd_FromText( <cText> [, <cDelim>] [, <nSkipRows>] [, <aUseCols>] [, <cDecimal>] [, @<aHeader>] ) --> pND',
  [('<cText>', 'text with lines of numbers')] + RDARGS, ('<pND>', 'matrix (rows x columns)'), RDDESC,
  ['x := nd_FromText( "a;b" + Chr( 10 ) + "1,5;2" + Chr( 10 ) + "3;" , ";", 1, NIL, ",", @h )',
   '? h[ 2 ]   // --> "b"', '? nd_ToString( x )   // --> [[1.5, 2], [3, nan]]'], ['nd_LoadTxt()', 'nd_ToText()'])
F(C, 'nd_LoadTxt()', S, 'read CSV file', 'nd_LoadTxt( <cFile> [, <cDelim>] [, <nSkipRows>] [, <aUseCols>] [, <cDecimal>] [, @<aHeader>] ) --> pND',
  [('<cFile>', 'file name')] + RDARGS, ('<pND>', 'matrix, NIL when file cannot be read'), RDDESC,
  ['c := hb_DirTemp() + "hbnumpy_doc.csv"', 'nd_SaveTxt( c, nd_FromArray( { { 1, 2 }, { 3, 4 } } ), ";", NIL, { "x", "y" } )',
   '? nd_ToString( nd_LoadTxt( c, ";", 1 ) )   // --> [[1, 2], [3, 4]]', 'FErase( c )'], ['nd_SaveTxt()', 'nd_FromText()'])
WRARGS = [('<cDelim>', 'field separator, default ","'), ('<cDecimal>', 'decimal separator, default "."'),
          ('<aHeader>', 'column names written as first line')]
F(C, 'nd_ToText()', S, 'array as CSV text', 'nd_ToText( <pND> [, <cDelim>] [, <cDecimal>] [, <aHeader>] ) --> cText',
  [('<pND>', '1D array (one column) or matrix')] + WRARGS, ('<cText>', 'lines of values'),
  'Numbers are written with the shortest text which reads back to exactly\nthe same value; NaN as nan, infinity as inf / -inf.',
  ['? nd_ToText( nd_FromArray( { { 1.5, 2 } } ), ";", ",", { "a", "b" } ) == "a;b" + Chr( 10 ) + "1,5;2" + Chr( 10 )   // --> .T.'],
  ['nd_SaveTxt()', 'nd_FromText()'])
F(C, 'nd_SaveTxt()', S, 'write CSV file', 'nd_SaveTxt( <cFile>, <pND> [, <cDelim>] [, <cDecimal>] [, <aHeader>] ) --> lOk',
  [('<cFile>', 'file name'), ('<pND>', '1D array or matrix')] + WRARGS, ('<lOk>', '.T. when file was written'), '',
  ['c := hb_DirTemp() + "hbnumpy_doc2.csv"', '? nd_SaveTxt( c, nd_Range( 1, 3 ) )   // --> .T.', 'FErase( c )'],
  ['nd_LoadTxt()', 'nd_ToText()'])

# =====================================================================
# FFT and signals
# =====================================================================
C = 'fft'
S = 'Fourier transform and signals'
CPLX = '''Complex values are passed and returned as two real arrays of the same
shape: real part and imaginary part. Any length is supported (fastest
for powers of 2). Forward transform is not scaled, inverse is scaled
by 1/n (as NumPy).'''
F(C, 'nd_FFT()', S, 'discrete Fourier transform', 'nd_FFT( <pRe> [, <pIm>] [, <nN>] [, <nAxis>=-1] ) --> { pRe, pIm }',
  [('<pRe>, <pIm>', 'real and optional imaginary part of input'), ('<nN>', 'length of transform: input is cut or padded with zeros'),
   ('<nAxis>', 'axis, default last')], ('{ <pRe>, <pIm> }', 'spectrum'), CPLX,
  ['r := nd_FFT( nd_FromArray( { 1, 2, 3, 4 } ) )', '? nd_ToString( r[ 1 ] )   // --> [10, -2, -2, -2]',
   '? nd_ToString( r[ 2 ] )   // --> [0, 2, 0, -2]'], ['nd_IFFT()', 'nd_RFFT()', 'nd_FFTFreq()'])
F(C, 'nd_IFFT()', S, 'inverse discrete Fourier transform', 'nd_IFFT( <pRe> [, <pIm>] [, <nN>] [, <nAxis>=-1] ) --> { pRe, pIm }',
  [('<pRe>, <pIm>', 'spectrum'), ('<nN>', 'length'), ('<nAxis>', 'axis, default last')], ('{ <pRe>, <pIm> }', 'signal'), CPLX,
  ['x := nd_FromArray( { 1, 2, 3, 4 } )', 'r := nd_FFT( x )', '? nd_AllClose( nd_IFFT( r[ 1 ], r[ 2 ] )[ 1 ], x )   // --> .T.'],
  ['nd_FFT()'])
F(C, 'nd_RFFT()', S, 'Fourier transform of real signal', 'nd_RFFT( <pReal> [, <nN>] [, <nAxis>=-1] ) --> { pRe, pIm }',
  [('<pReal>', 'real input'), ('<nN>', 'length'), ('<nAxis>', 'axis, default last')],
  ('{ <pRe>, <pIm> }', 'non-negative frequencies only (n/2 + 1 values)'), CPLX,
  ['r := nd_RFFT( nd_FromArray( { 1, 2, 3, 4 } ) )', '? nd_ToString( r[ 1 ] )   // --> [10, -2, -2]'],
  ['nd_IRFFT()', 'nd_RFFTFreq()', 'nd_CAbs()'])
F(C, 'nd_IRFFT()', S, 'inverse of nd_RFFT()', 'nd_IRFFT( <pRe>, <pIm> [, <nN>] [, <nAxis>=-1] ) --> pReal',
  [('<pRe>, <pIm>', 'half spectrum from nd_RFFT()'), ('<nN>', 'output length, default 2 * (m - 1);\ngive it for odd lengths'),
   ('<nAxis>', 'axis, default last')], ('<pReal>', 'real signal'), '',
  ['x := nd_FromArray( { 1, 2, 3, 4, 5 } )', 'r := nd_RFFT( x )', '? nd_AllClose( nd_IRFFT( r[ 1 ], r[ 2 ], 5 ), x )   // --> .T.'],
  ['nd_RFFT()'])
for (n, inv) in [('FFT2', False), ('IFFT2', True)]:
    F(C, 'nd_%s()' % n, S, ('inverse ' if inv else '') + '2D Fourier transform', 'nd_%s( <pRe> [, <pIm>] ) --> { pRe, pIm }' % n,
      [('<pRe>, <pIm>', 'arrays with at least 2 dimensions (transform over last two)')], ('{ <pRe>, <pIm> }', 'result'), CPLX,
      ['r := nd_FFT2( nd_Ones( { 2, 2 } ) )', '? nd_ToString( r[ 1 ] )   // --> [[4, 0], [0, 0]]'] if not inv else
      ['m := nd_FromArray( { { 1, 2 }, { 3, 4 } } )', 'r := nd_FFT2( m )', '? nd_AllClose( nd_IFFT2( r[ 1 ], r[ 2 ] )[ 1 ], m )   // --> .T.'],
      ['nd_FFT()'])
F(C, 'nd_FFTFreq()', S, 'frequencies of nd_FFT() result', 'nd_FFTFreq( <nN> [, <nD>=1] ) --> pND',
  [('<nN>', 'transform length'), ('<nD>', 'sample spacing (1 / sample rate)')], ('<pND>', 'frequency of each bin'), '',
  ['? nd_ToString( nd_FFTFreq( 4 ) )   // --> [0, 0.25, -0.5, -0.25]'], ['nd_RFFTFreq()', 'nd_FFTShift()'])
F(C, 'nd_RFFTFreq()', S, 'frequencies of nd_RFFT() result', 'nd_RFFTFreq( <nN> [, <nD>=1] ) --> pND',
  [('<nN>', 'transform length'), ('<nD>', 'sample spacing')], ('<pND>', 'n/2 + 1 frequencies'), '',
  ['? nd_ToString( nd_RFFTFreq( 100, 0.01 ) )   // --> ' + '[' + ', '.join(str(i) for i in range(51)) + ']'],
  ['nd_RFFT()'])
F(C, 'nd_FFTShift()', S, 'move zero frequency to the center', 'nd_FFTShift( <pND> [, <nAxis>] ) --> pND',
  [A_ND, ('<nAxis>', 'axis, default all axes')], ('<pND>', 'rolled copy'), '',
  ['? nd_ToString( nd_FFTShift( nd_Range( 0, 4 ) ) )   // --> [3, 4, 0, 1, 2]'], ['nd_IFFTShift()'])
F(C, 'nd_IFFTShift()', S, 'inverse of nd_FFTShift()', 'nd_IFFTShift( <pND> [, <nAxis>] ) --> pND',
  [A_ND, ('<nAxis>', 'axis, default all axes')], ('<pND>', 'rolled copy'), '',
  ['? nd_ToString( nd_IFFTShift( nd_FromArray( { 3, 4, 0, 1, 2 } ) ) )   // --> [0, 1, 2, 3, 4]'], ['nd_FFTShift()'])
F(C, 'nd_CAbs()', S, 'magnitude of complex numbers', 'nd_CAbs( <pRe>, <pIm> ) --> pND',
  [('<pRe>, <pIm>', 'real and imaginary parts')], ('<pND>', 'sqrt(re^2 + im^2), e.g. amplitude spectrum'), '',
  ['? nd_ToString( nd_CAbs( nd_FromArray( { 3 } ), nd_FromArray( { 4 } ) ) )   // --> [5]'], ['nd_Angle()'])
F(C, 'nd_Angle()', S, 'phase of complex numbers', 'nd_Angle( <pRe>, <pIm> ) --> pND',
  [('<pRe>, <pIm>', 'real and imaginary parts')], ('<pND>', 'angle in radians -pi..pi'), '',
  ['? nd_ToString( nd_Angle( nd_FromArray( { 0 } ), nd_FromArray( { 1 } ) ) )   // --> [1.570796327]'], ['nd_CAbs()'])
F(C, 'nd_Convolve()', S, 'convolution', 'nd_Convolve( <pA>, <pV> [, <cMode>="full"] ) --> pND',
  [('<pA>, <pV>', '1D arrays'), ('<cMode>', '"full", "same" (length of longer input) or "valid"\n(only full overlap)')],
  ('<pND>', 'convolution'), 'Long inputs are computed by FFT, short ones directly.',
  ['a := nd_FromArray( { 1, 2, 3 } )', 'v := nd_FromArray( { 0, 1, 0.5 } )',
   '? nd_ToString( nd_Convolve( a, v ) )   // --> [0, 1, 2.5, 4, 1.5]',
   '? nd_ToString( nd_Convolve( a, v, "same" ) )   // --> [1, 2.5, 4]'], ['nd_Correlate()', 'nd_PolyMul()'])
F(C, 'nd_Correlate()', S, 'cross-correlation', 'nd_Correlate( <pA>, <pV> [, <cMode>="valid"] ) --> pND',
  [('<pA>, <pV>', '1D arrays'), ('<cMode>', '"valid", "same" or "full"')], ('<pND>', 'correlation'), '',
  ['a := nd_FromArray( { 1, 2, 3 } )', 'v := nd_FromArray( { 0, 1, 0.5 } )',
   '? nd_ToString( nd_Correlate( a, v ) )   // --> [3.5]',
   '? nd_ToString( nd_Correlate( a, v, "full" ) )   // --> [0.5, 2, 3.5, 3, 0]'], ['nd_Convolve()'])

# =====================================================================
# polynomials
# =====================================================================
C = 'poly'
S = 'Polynomials'
PC = ('<pCoef>|<aCoef>', 'coefficients from the highest power, e.g. { 1, -3, 2 } is\nx^2 - 3x + 2')
F(C, 'nd_PolyVal()', S, 'value of polynomial', 'nd_PolyVal( <pCoef>|<aCoef>, <nX>|<pX> ) --> nY | pY',
  [PC, ('<nX>|<pX>', 'point(s)')], ('<nY> | <pY>', 'value(s)'), 'Horner scheme.',
  ['? nd_PolyVal( { 1, 2, 3 }, 2 )   // --> 11', '? nd_ToString( nd_PolyVal( { 1, 0, -1 }, nd_Range( 0, 2 ) ) )   // --> [-1, 0, 3]'],
  ['nd_PolyFit()', 'nd_Roots()'])
F(C, 'nd_PolyFit()', S, 'least squares polynomial fit', 'nd_PolyFit( <pX>, <pY>, <nDeg> ) --> pCoef',
  [('<pX>, <pY>', 'points (1D arrays of the same size)'), ('<nDeg>', 'degree of polynomial')],
  ('<pCoef>', 'coefficients from the highest power'), '',
  ['x := nd_Range( 0, 9 )', 'y := nd_PolyVal( { 2, -3, 1 }, x )',
   '? nd_AllClose( nd_PolyFit( x, y, 2 ), nd_FromArray( { 2, -3, 1 } ) )   // --> .T.'], ['nd_PolyVal()', 'nd_LstSq()'])
F(C, 'nd_Roots()', S, 'roots of polynomial', 'nd_Roots( <pCoef>|<aCoef> ) --> { pRe, pIm }', [PC],
  ('{ <pRe>, <pIm> }', 'real and imaginary parts of roots'), 'Eigenvalues of companion matrix (as NumPy).',
  ['r := nd_Roots( { 1, -3, 2 } )', '? nd_ToString( nd_Sort( r[ 1 ] ) )   // --> [1, 2]',
   'r := nd_Roots( { 1, 0, 1 } )   // x^2 + 1', '? nd_ToString( r[ 2 ] )   // --> [1, -1]'], ['nd_PolyVal()', 'nd_Eig()'])
F(C, 'nd_PolyDer()', S, 'derivative of polynomial', 'nd_PolyDer( <pCoef>|<aCoef> [, <nOrder>=1] ) --> pCoef',
  [PC, ('<nOrder>', 'order of derivative')], ('<pCoef>', 'coefficients'), '',
  ['? nd_ToString( nd_PolyDer( { 1, 2, 3 } ) )   // --> [2, 2]'], ['nd_PolyInt()'])
F(C, 'nd_PolyInt()', S, 'integral of polynomial', 'nd_PolyInt( <pCoef>|<aCoef> [, <nOrder>=1] [, <nK>=0] ) --> pCoef',
  [PC, ('<nOrder>', 'how many times to integrate'), ('<nK>', 'integration constant')], ('<pCoef>', 'coefficients'), '',
  ['? nd_ToString( nd_PolyInt( { 3, 2, 1 } ) )   // --> [1, 1, 1, 0]'], ['nd_PolyDer()'])
for (n, one, r) in [('PolyAdd', 'sum', '[1, 2, 3]'), ('PolySub', 'difference', '[-1, 0, 1]')]:
    F(C, 'nd_%s()' % n, S, one + ' of polynomials', 'nd_%s( <p1>, <p2> ) --> pCoef' % n,
      [('<p1>, <p2>', 'coefficients (ND or Harbour arrays)')], ('<pCoef>', 'coefficients'), '',
      ['? nd_ToString( nd_%s( { 1, 2 }, { 1, 1, 1 } ) )   // --> %s' % (n, r)], ['nd_PolyMul()'])
F(C, 'nd_PolyMul()', S, 'product of polynomials', 'nd_PolyMul( <p1>, <p2> ) --> pCoef',
  [('<p1>, <p2>', 'coefficients')], ('<pCoef>', 'coefficients'), '',
  ['? nd_ToString( nd_PolyMul( { 1, 1 }, { 1, -1 } ) )   // --> [1, 0, -1]'], ['nd_PolyDiv()', 'nd_Convolve()'])
F(C, 'nd_PolyDiv()', S, 'division of polynomials', 'nd_PolyDiv( <pNum>, <pDen> ) --> { pQuotient, pRemainder }',
  [('<pNum>, <pDen>', 'coefficients')], ('{ <pQuotient>, <pRemainder> }', 'coefficients'), '',
  ['r := nd_PolyDiv( { 1, 2, 3 }, { 1, 1 } )', '? nd_ToString( r[ 1 ] )   // --> [1, 1]', '? nd_ToString( r[ 2 ] )   // --> [2]'],
  ['nd_PolyMul()'])

# =====================================================================
# class
# =====================================================================
C = 'class'
S = 'TNDArray class'
F(C, 'NDArray()', S, 'create TNDArray object',
  'NDArray( <xValue> ) --> oNDArray',
  [('<xValue>', 'Harbour array, number, ND array (wrapped, not copied) or\nTNDArray object (copied)')],
  ('<oNDArray>', 'TNDArray object'),
  '''Object interface to ND arrays. Every nd_<Name>( <pND>, ... ) function is
available as method o:<Name>( ... ), ND results are returned as objects.

Operators: + - * / % ^ and < <= > >= work element by element.
o[ i ] returns element or sub-array, o[ i ] := x changes it.
o:T is transposed array, o:pND the underlying ND pointer.

Harbour limitations: a number on the left side (2 * o) and unary
minus (-o) are not supported - use o * 2 and o:Negative(). Operators
== and != are not overloaded (IF o == NIL must keep working), use
o:EQ() and o:NE(). o[ i ][ j ] := x does not change o (o[ i ] is a
copy), use o:Set( i, j, x ).

All nd_*() functions accept TNDArray objects in place of ND arrays.''',
  ['o := NDArray( { { 1, 2 }, { 3, 4 } } )', '? o:Sum()   // --> 10', '? ( o * 2 + 1 ):ToString()   // --> [[3, 5], [7, 9]]',
   '? o:T:ToString()   // --> [[1, 3], [2, 4]]', '? o:MatMul( o ):ToString()   // --> [[7, 10], [15, 22]]',
   '? o[ 2 ][ 1 ]   // --> 3', '? NDArray( { 3, 1, 2 } ):Sort():CumSum():ToString()   // --> [1, 3, 6]',
   '? nd_Sum( o )   // --> 10'], ['TNDArray()', 'nd_FromArray()'])
F(C, 'TNDArray()', S, 'ND array class',
  'TNDArray():New( <xValue> ) --> oNDArray',
  [('<xValue>', 'as NDArray()')], ('<oNDArray>', 'new object'), 'See NDArray().',
  ['? TNDArray():New( { 1, 2 } ):Size()   // --> 2'], ['NDArray()'])

# =====================================================================
# output
# =====================================================================
FILES = {
    'create': 'Creation and conversion', 'access': 'Element access and shape', 'arith': 'Arithmetic',
    'math': 'Math functions', 'reduce': 'Reductions and products', 'linalg': 'Linear algebra',
    'stats': 'Sorting and statistics', 'random': 'Random numbers', 'io': 'Text input and output',
    'fft': 'Fourier transform', 'poly': 'Polynomials', 'class': 'Class'}


NUMPY = {
    'Create': 'numpy.full()', 'FromArray': 'numpy.array()', 'ToArray': 'ndarray.tolist()',
    'Range': 'numpy.arange()', 'Copy': 'ndarray.copy()', 'Shape': 'ndarray.shape', 'NDim': 'ndarray.ndim',
    'Size': 'ndarray.size', 'Len': 'len()', 'ToString': 'str()', 'Get': 'a[i, j]', 'Set': 'a[i, j] = x',
    'Fill': 'ndarray.fill()', 'Slice': 'a[from:to:step]', 'Flatten': 'ndarray.flatten()',
    'Concat': 'numpy.concatenate()', 'Compress': 'a[mask]', 'Sub': 'numpy.subtract()', 'Mul': 'numpy.multiply()',
    'Div': 'numpy.divide()', 'GT': 'numpy.greater()', 'GE': 'numpy.greater_equal()', 'LT': 'numpy.less()',
    'LE': 'numpy.less_equal()', 'EQ': 'numpy.equal()', 'NE': 'numpy.not_equal()', 'ArcSin': 'numpy.arcsin()',
    'ArcCos': 'numpy.arccos()', 'ArcTan': 'numpy.arctan()', 'CountNonZero': 'numpy.count_nonzero()',
    'CountValid': 'numpy.count_nonzero(~numpy.isnan(a))', 'Det': 'numpy.linalg.det()',
    'Solve': 'numpy.linalg.solve()', 'Inv': 'numpy.linalg.inv()', 'MatrixPower': 'numpy.linalg.matrix_power()',
    'LU': 'scipy.linalg.lu()', 'Cholesky': 'numpy.linalg.cholesky()', 'QR': 'numpy.linalg.qr()',
    'EigH': 'numpy.linalg.eigh()', 'EigValsH': 'numpy.linalg.eigvalsh()', 'Eig': 'numpy.linalg.eig()',
    'EigVals': 'numpy.linalg.eigvals()', 'SVD': 'numpy.linalg.svd()', 'MatrixRank': 'numpy.linalg.matrix_rank()',
    'Cond': 'numpy.linalg.cond()', 'Pinv': 'numpy.linalg.pinv()', 'LstSq': 'numpy.linalg.lstsq()',
    'Norm': 'numpy.linalg.norm()', 'Seed': 'numpy.random.seed()', 'Rand': 'numpy.random.random()',
    'Uniform': 'numpy.random.uniform()', 'RandInt': 'numpy.random.randint()',
    'RandN': 'numpy.random.standard_normal()', 'Normal': 'numpy.random.normal()',
    'LogNormal': 'numpy.random.lognormal()', 'Exponential': 'numpy.random.exponential()',
    'Gamma': 'numpy.random.gamma()', 'Beta': 'numpy.random.beta()', 'ChiSquare': 'numpy.random.chisquare()',
    'Poisson': 'numpy.random.poisson()', 'Binomial': 'numpy.random.binomial()',
    'Permutation': 'numpy.random.permutation()', 'Shuffle': 'numpy.random.shuffle()',
    'Choice': 'numpy.random.choice()', 'FromText': 'numpy.genfromtxt()', 'LoadTxt': 'numpy.genfromtxt()',
    'ToText': 'numpy.savetxt()', 'SaveTxt': 'numpy.savetxt()', 'FFT': 'numpy.fft.fft()', 'IFFT': 'numpy.fft.ifft()',
    'RFFT': 'numpy.fft.rfft()', 'IRFFT': 'numpy.fft.irfft()', 'FFT2': 'numpy.fft.fft2()', 'IFFT2': 'numpy.fft.ifft2()',
    'FFTFreq': 'numpy.fft.fftfreq()', 'RFFTFreq': 'numpy.fft.rfftfreq()', 'FFTShift': 'numpy.fft.fftshift()',
    'IFFTShift': 'numpy.fft.ifftshift()', 'CAbs': 'numpy.abs() of complex array', 'Angle': 'numpy.angle()',
    'IsNaN': 'numpy.isnan()', 'IsInf': 'numpy.isinf()', 'IsFinite': 'numpy.isfinite()',
    'NanToNum': 'numpy.nan_to_num()', 'IsClose': 'numpy.isclose()', 'AllClose': 'numpy.allclose()',
    'ArrayEqual': 'numpy.array_equal()', 'SearchSorted': 'numpy.searchsorted()', 'Trunc': 'numpy.trunc()',
    'CumSum': 'numpy.cumsum()', 'CumProd': 'numpy.cumprod()', 'NanCumSum': 'numpy.nancumsum()',
    'NanCumProd': 'numpy.nancumprod()', 'Ptp': 'numpy.ptp()', 'Bincount': 'numpy.bincount()',
    'PolyVal': 'numpy.polyval()', 'PolyFit': 'numpy.polyfit()', 'PolyDer': 'numpy.polyder()',
    'PolyInt': 'numpy.polyint()', 'PolyAdd': 'numpy.polyadd()', 'PolySub': 'numpy.polysub()',
    'PolyMul': 'numpy.polymul()', 'PolyDiv': 'numpy.polydiv()', 'Roots': 'numpy.roots()',
    'NDArray': 'numpy.array()', 'TNDArray': 'numpy.ndarray', 'Val': None, 'Str': None, 'IsND': None}
NP_SAME = set('zeros ones eye linspace reshape transpose take where add power mod maximum minimum round clip '
              'sqrt exp log log10 log2 sin cos tan sinh cosh tanh abs floor ceil sign negative square reciprocal '
              'sum prod mean min max argmin argmax all any var std nansum nanprod nanmean nanmin nanmax nanargmin '
              'nanargmax nanvar nanstd matmul dot outer trace diag triu tril sort argsort unique diff median '
              'percentile quantile nanmedian nanpercentile nanquantile histogram digitize cov corrcoef average '
              'convolve correlate'.split())


def block(tag, text, out):
    out.append('   $%s$' % tag)
    for line in text.split('\n'):
        out.append(('      ' + line).rstrip())


def doc_entry(e):
    out = ['/* $DOC$']
    block('NAME', e['name'], out)
    block('CATEGORY', 'hbnumpy', out)
    block('SUBCATEGORY', e['sub'], out)
    block('ONELINER', e['one'], out)
    block('SYNTAX', e['syn'], out)
    if e['args']:
        w = max(len(a) for a, _ in e['args'])
        w = min(max(w, 14), 22)
        lines = []
        for a, t in e['args']:
            tl = t.split('\n')
            if len(a) > w:
                lines.append(a)
                lines += [' ' * (w + 1) + x for x in tl]
            else:
                lines.append(a.ljust(w) + ' ' + tl[0])
                lines += [' ' * (w + 1) + x for x in tl[1:]]
        block('ARGUMENTS', '\n'.join(lines), out)
    else:
        block('ARGUMENTS', 'None', out)
    if e['ret']:
        a, t = e['ret']
        tl = t.split('\n')
        block('RETURNS', '\n'.join([a] + ['   ' + x for x in tl]) if len(a) > 14 else
              '\n'.join([a.ljust(14) + ' ' + tl[0]] + [' ' * 15 + x for x in tl[1:]]), out)
    else:
        block('RETURNS', 'NIL', out)
    block('DESCRIPTION', e['desc'] if e['desc'] else e['one'][0].upper() + e['one'][1:] + '.', out)
    if e['ex']:
        block('EXAMPLES', '\n'.join(e['ex']), out)
    block('STATUS', 'Ready', out)
    base = e['name'].replace('nd_', '').replace('()', '')
    np_name = NUMPY.get(base, 'numpy.' + base.lower() + '()' if base.lower() in NP_SAME else None)
    comp = 'Harbour extension' + (', NumPy equivalent: ' + np_name + '.' if np_name else '.')
    if e['comp']:
        comp += '\n' + e['comp']
    block('COMPLIANCE', comp, out)
    block('PLATFORMS', 'All', out)
    block('FILES', 'Library is hbnumpy.', out)
    if e['see']:
        block('SEEALSO', ', '.join(s for s in e['see'] if s != e['name']), out)
    out.append('   $END$')
    out.append(' */')
    return '\n'.join(out)


os.makedirs(os.path.join(ROOT, 'doc', 'en'), exist_ok=True)
byfile = {}
for f, e in DOCS:
    byfile.setdefault(f, []).append(e)
for f, entries in byfile.items():
    with open(os.path.join(ROOT, 'doc', 'en', f + '.txt'), 'w', newline='\n') as fh:
        fh.write('\n\n'.join(doc_entry(e) for e in entries) + '\n')

# ---------------------------------------------------------------------
# example test program
# ---------------------------------------------------------------------
VARS = 'a, b, c, h, l, m, o, r, s, t, v, x, y'
procs = []
calls = []
nchk = 0
for i, (f, e) in enumerate(DOCS):
    if not e['ex']:
        continue
    pname = 'Ex%03d' % i
    body = []
    k = 0
    for line in e['ex']:
        m = re.match(r'^\?\s*(.*?)\s*//\s*-->\s*(.*)$', line)
        if m:
            expr, exp = m.group(1), m.group(2).strip()
            k += 1
            nchk += 1
            if exp.startswith('['):
                exp = '"' + exp + '"'
            body.append('   ExCheck( "%s #%d", %s, %s )' % (e['name'], k, expr, exp))
        else:
            body.append('   ' + re.sub(r'\s*//.*$', '', line))
    procs.append('STATIC PROCEDURE %s()\n   LOCAL %s\n\n%s\n\n   RETURN\n' % (pname, VARS, '\n'.join(body)))
    calls.append('   %s()' % pname)

prg = '''/* Generated from the documentation (doc/en/*.txt) - do not edit.
 * Runs every example of the documentation and compares the result
 * with the value shown after // --> */

#pragma -w1

STATIC s_nPass := 0, s_nFail := 0

PROCEDURE Main()

   nd_Seed( 2026 )

%s

   ? "documentation examples passed:", hb_ntos( s_nPass ), " failed:", hb_ntos( s_nFail )
   ErrorLevel( iif( s_nFail == 0, 0, 1 ) )

   RETURN

STATIC PROCEDURE ExCheck( cName, xGot, xExp )

   LOCAL lOk

   IF ValType( xGot ) == "N" .AND. ValType( xExp ) == "N"
      lOk := Abs( xGot - xExp ) <= 0.0000001 * Max( 1, Abs( xExp ) )
   ELSE
      lOk := ValType( xGot ) == ValType( xExp ) .AND. xGot == xExp
   ENDIF
   IF lOk
      ++s_nPass
   ELSE
      ++s_nFail
      ? "FAIL:", cName, "got:", hb_ValToExp( xGot ), "expected:", hb_ValToExp( xExp )
   ENDIF

   RETURN

%s''' % ('\n'.join(calls), '\n'.join(procs))
with open(os.path.join(ROOT, 'tests', 'docex.prg'), 'w', newline='\n') as fh:
    fh.write(prg)

names = [e['name'] for _, e in DOCS]
print('entries:', len(DOCS), 'files:', len(byfile), 'checks:', nchk)
dups = set(n for n in names if names.count(n) > 1)
if dups:
    print('DUPLICATE:', dups)
