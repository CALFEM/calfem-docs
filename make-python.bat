@ECHO OFF
setlocal

pushd %~dp0

REM Command file for Sphinx documentation

if "%SPHINXBUILD%" == "" (
	set SPHINXBUILD=sphinx-build
)
set SOURCEDIR=source
set BUILDDIR=build\python

%SPHINXBUILD% >NUL 2>NUL
if errorlevel 9009 (
	echo.
	echo.The 'sphinx-build' command was not found. Make sure you have Sphinx
	echo.installed, then set the SPHINXBUILD environment variable to point
	echo.to the full path of the 'sphinx-build' executable. Alternatively you
	echo.may add the Sphinx directory to PATH.
	echo.
	echo.If you don't have Sphinx installed, grab it from
	echo.https://www.sphinx-doc.org/
	exit /b 1
)

if "%1" == "" goto help

%SPHINXBUILD% -M %1 %SOURCEDIR% %BUILDDIR% -c source\conf_python -t python %SPHINXOPTS% %O%
if errorlevel 1 set BUILD_FAILED=1
REM On Windows, Sphinx's latex\make.bat ignores latexmk errors, so a fatal
REM LaTeX error still exits 0 with a truncated PDF. Check the log instead.
if /I not "%1" == "latexpdf" goto end
findstr /B /C:"! " "%BUILDDIR%\latex\*.log" >NUL 2>NUL
if errorlevel 1 goto end
echo.
echo.LaTeX reported errors, the PDF is incomplete:
findstr /B /C:"! " "%BUILDDIR%\latex\*.log"
set BUILD_FAILED=1
goto end

:help
%SPHINXBUILD% -M help %SOURCEDIR% %BUILDDIR% %SPHINXOPTS% %O%

:end
popd
if defined BUILD_FAILED exit /b 1
