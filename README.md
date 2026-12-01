# hbnumpy

NumPy-like numeric arrays for [Harbour](https://harbour.github.io/): linear algebra, statistics,
random numbers, FFT, polynomials and CSV, in plain C with no dependencies.

## Why

Harbour programs work with numbers all day: invoices, ledgers, stock, payroll. Yet there was
no numeric library. Averages, trends, regressions and forecasts were hand-written loops over
arrays, or meant exporting the data to Python.

Much of Python's place in science and machine learning comes from NumPy: one fast array type
that everything else is built on. hbnumpy brings that foundation to Harbour, so the numbers can
stay in the application that already has them. A sales trend, a least-squares fit, a
correlation, a percentile or a smoothed signal is now one function call, at C speed, with no
second language next to the program.

It does not try to replace Python's ecosystem (SciPy, pandas, scikit-learn). It is the base
layer, made for Harbour: 1-based indexes, Harbour run-time errors, and an object interface.

```harbour
PROCEDURE Main()

   LOCAL x := nd_Range( 1, 12 )                          // months
   LOCAL y := nd_FromArray( { 110, 115, 121, 119, 130, 138, 135, 147, 150, 158, 161, 170 } )
   LOCAL p := nd_PolyFit( x, y, 1 )                      // straight line through the sales
   LOCAL m := NDArray( { { 4, 7 }, { 2, 6 } } )           // object interface

   ? "trend per month:", nd_Get( p, 1 )                 // 5.37
   ? "forecast for month 13:", nd_PolyVal( p, 13 )      // 172.74
   ? "median:", nd_Median( y ), " std:", nd_Std( y )    // 136.5  18.74

   ? m:Inv():ToString()                                  // [[0.6, -0.7], [-0.2, 0.4]]
   ? ( m * 2 + 1 ):ToString()                            // [[9, 15], [5, 13]]

   RETURN
```

## Build and use

```
git clone https://github.com/digikv/hbnumpy
cd hbnumpy
hbmk2 hbnumpy.hbp                          -> lib/<platform>/<compiler>/
```

Then link programs with `hbnumpy.hbc`:

```
hbmk2 myprog.prg ..\hbnumpy\hbnumpy.hbc
```

Or add the line `..\hbnumpy\hbnumpy.hbc` to your `.hbp`. Build the library with the same
compiler as the program.

Tested with Harbour 3.2 on:

| Platform | Compilers |
|---|---|
| Windows | MinGW 32 / 64-bit, MSVC 32 / 64-bit (Visual Studio 2019 and newer) |
| Linux | gcc 32 / 64-bit |
| Android | NDK clang (arm64) |

## What is included

186 functions, each documented with syntax and examples in `doc/en/*.txt` (hbdoc format).

| Area | Functions |
|---|---|
| Creation | nd_Create, Zeros, Ones, Eye, FromArray, ToArray, Range, Linspace, Copy, ToString, Val, Str |
| Access, shape | nd_Get, Set, Fill, Slice, Take, Where, Compress, Reshape, Flatten, Transpose, Concat, Shape, NDim, Size, Len |
| Arithmetic | nd_Add, Sub, Mul, Div, Power, Mod, Maximum, Minimum, GT/GE/LT/LE/EQ/NE, Round, Clip, IsClose, AllClose, ArrayEqual |
| Math | nd_Sqrt, Exp, Log, Log10, Log2, Sin, Cos, Tan, ArcSin, ArcCos, ArcTan, Sinh, Cosh, Tanh, Abs, Floor, Ceil, Trunc, Sign, Negative, Square, Reciprocal |
| Reductions | nd_Sum, Prod, Mean, Min, Max, ArgMin, ArgMax, Var, Std, All, Any, CountNonZero, Nan* variants, CountValid, MatMul, Dot, Outer |
| Linear algebra | nd_Det, Solve, Inv, MatrixPower, LU, Cholesky, QR, Eig, EigVals, EigH, EigValsH, SVD, Pinv, LstSq, MatrixRank, Cond, Norm, Trace, Diag, Triu, Tril |
| Sorting, statistics | nd_Sort, ArgSort, SearchSorted, Unique, CumSum, CumProd, Diff, Median, Percentile, Quantile, Ptp, Histogram, Digitize, Bincount, Cov, Corrcoef, Average, IsNaN, IsInf, IsFinite, NanToNum |
| Random | nd_Seed, Rand, Uniform, RandInt, RandN, Normal, LogNormal, Exponential, Gamma, Beta, ChiSquare, Poisson, Binomial, Permutation, Shuffle, Choice |
| Text / CSV | nd_FromText, LoadTxt, ToText, SaveTxt |
| Fourier | nd_FFT, IFFT, RFFT, IRFFT, FFT2, IFFT2, FFTFreq, RFFTFreq, FFTShift, IFFTShift, CAbs, Angle, Convolve, Correlate |
| Polynomials | nd_PolyVal, PolyFit, Roots, PolyDer, PolyInt, PolyAdd, PolySub, PolyMul, PolyDiv |
| Class | NDArray(), TNDArray |

## Rules (differences from NumPy)

- **Indexes and axes are 1-based**, as everywhere in Harbour. A negative index counts from the
  end (-1 is the last element). For a matrix, axis 1 gives a result per column, axis 2 per row.
- **Ranges include the end**: `nd_Range( 1, 5 )` is `[1, 2, 3, 4, 5]`, and
  `nd_Slice( a, { 2, 4 } )` takes elements 2, 3 and 4 (like FOR..NEXT). Positions returned by
  ArgSort, ArgMax, SearchSorted and the like are 1-based.
- **Every function returns a new array.** There are no views; only `nd_Set()` and `nd_Fill()`
  change an array in place. Assigning an array to another variable does not copy it: use
  `nd_Copy()`.
- **One element type**: C `double`. Logical results (comparisons, IsNaN) are arrays of 0 and 1.
- **Complex numbers** are pairs of real arrays `{ re, im }` (FFT, Eig, Roots).
- **Broadcasting** works as in NumPy for all element-wise functions: `nd_Add( matrix, row )`,
  `nd_Mul( a, 2 )`, `nd_Sub( 10, a )`.
- **NaN and infinity** do not raise errors: `nd_Div( a, 0 )` gives inf or nan. Missing CSV
  values are read as NaN. The `nd_Nan*()` functions skip NaN.
- **Errors** (bad arguments, different shapes, singular matrix) raise normal Harbour run-time
  errors.
- **Rounding** of halves is away from zero (as `Round()`); NumPy rounds halves to even.
  `nd_Mod()` follows NumPy (the result has the sign of the divisor).
- **Random numbers** use xoshiro256** with a separate state per thread. `nd_RandInt( 1, 6 )`
  includes both ends.

## TNDArray class

`NDArray( x )` wraps an array in an object. Every `nd_Name( a, ... )` is available as
`o:Name( ... )`, and array results come back as objects:

```harbour
o := NDArray( { 3, 1, 2 } )
? o:Sort():CumSum():ToString()    // [1, 3, 6]
? ( o - o:Mean() ):Abs():Max()    // 1
? o[ 1 ]                          // 3
o[ 1 ] := 10
```

The operators `+ - * / % ^ < <= > >=` work element by element. `o:T` is the transpose and
`o:pND` the plain array. All `nd_*()` functions also accept TNDArray objects.

These are limits of Harbour operator overloading:
- a number on the left (`2 * o`) and unary minus (`-o`) are not possible: write `o * 2` and
  `o:Negative()`;
- `==` and `!=` are not overloaded, so that `o == NIL` keeps working: use `o:EQ( x )`,
  `o:NE( x )`;
- `o[ i ][ j ] := x` changes only a copy: use `o:Set( i, j, x )`.

## Performance

Measured with a 32-bit MinGW build on a modest machine:

| Operation | Time |
|---|---|
| nd_Sort, 1M values | 0.24 s (ASort 1.0 s) |
| nd_Median, 1M values | 0.04 s |
| nd_Rand, 1M values | 0.02 s |
| nd_FFT, 2^20 values | 0.4 s (other lengths about 6x slower) |
| nd_Inv / nd_SVD / nd_Eig, 200x200 | 0.02 / 0.23 / 0.19 s |
| nd_SaveTxt / nd_LoadTxt, 1M numbers with 2 decimals | 0.2 / 0.13 s |

## Tests and documentation

```
cd tests
hbmk2 test.prg && test          unit tests (HBNUMPY_SEED=<n> changes the random seed)
hbmk2 docex.prg && docex        runs every example of doc/en/*.txt and checks its result
hbmk2 classmin.prg && classmin  a program that uses only the class (link check)
```

The documentation is generated by `tools/docgen.py`, together with `tests/docex.prg`. Every
`// -->` result in the documentation is executed and compared, so the examples cannot drift
from the code. To change the docs, edit `tools/docgen.py` and run
`python tools/docgen.py .` from the repository root.

## License

The same license as Harbour: GPL 2 or later, with the Harbour exception, which allows linking
into programs under any license (see `LICENSE.txt` and the file headers).

## Support

This library is developed in my spare time. If it helps you in your work, a voluntary donation to support further development is warmly appreciated:

- **PayPal:** `digikv@yahoo.com` ([donate](https://www.paypal.com/donate/?business=digikv%40yahoo.com&currency_code=EUR))
