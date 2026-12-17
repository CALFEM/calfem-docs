.. _ifft:
.. index::
   single: ifft
   single: inverse fast Fourier transform
   single: frequency domain
   single: time domain
   pair: Fourier; inverse transform
   pair: dynamics; time domain

ifft
^^^^

.. only:: python

   .. admonition:: MATLAB built-in

      ``ifft`` is a MATLAB built-in function and not part of CALFEM. In Python, use
      ``numpy.fft.ifft``, which uses the same conventions: ``x = np.fft.ifft(y, N)``.

:Purpose:

    Transform function in frequency domain to time domain.

:Syntax:

    .. code-block:: matlab

        x = ifft(y)
        x = ifft(y, N)

:Description:

    ``ifft`` transforms a function in the frequency domain to a function in the time domain.

    The function to be transformed is given in the vector ``y``. Each row in ``y`` contains Fourier terms in the interval :math:`-\infty \leq \omega \leq +\infty`.

    The ``ifft`` command can be used with one or two input arguments. The scalar variable ``N`` can be used to specify the number of frequencies used in the Fourier transform. The size of the output vector in this case will be equal to ``N``. See also the description of the command ``fft``.

    The inverse Fourier coefficients :math:`x(j)`, stored in the variable ``x``, are computed according to

    .. math::

        x(j) = \frac{1}{N} \sum_{k=1}^N y(k) \omega_N^{-(j-1)(k-1)},

    where

    .. math::

        \omega_N = e^{-2 \pi i / N}.


    .. note::

        This is a MATLAB built-in function.

:Example:

    Transforming the Fourier coefficients of the sine signal from the ``fft`` example back gives the original signal, apart from rounding errors.

    .. only:: python

        .. code-block:: python

            import numpy as np

            dt = 0.1
            t = np.arange(0.0, 2.0, dt)
            g = np.sin(2 * np.pi * 2.0 * t)

            p = np.fft.fft(g)
            x = np.fft.ifft(p)
            print(np.max(np.abs(x.real - g)))

        .. code-block:: none
            :caption: Output

            2.220446049250313e-16

    .. only:: matlab

        .. code-block:: matlab

            dt = 0.1;
            t = 0:dt:1.9;
            g = sin(2*pi*2.0*t);

            p = fft(g);
            x = ifft(p);
            err = max(abs(real(x) - g))

        .. code-block:: none
            :caption: Output

            err =
               3.3307e-16

:See also:

    :ref:`fft`
