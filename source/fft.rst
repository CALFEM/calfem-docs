.. _fft:
.. index::
   single: fft
   single: fast Fourier transform
   single: frequency domain
   single: time domain
   pair: Fourier; transform
   pair: dynamics; frequency domain

fft
^^^

.. only:: python

   .. admonition:: MATLAB built-in

      ``fft`` is a MATLAB built-in function and not part of CALFEM. In Python, use
      ``numpy.fft.fft``, which uses the same conventions: ``p = np.fft.fft(g, N)``.

:Purpose:

    Transform functions in time domain to frequency domain.

:Syntax:

    .. code-block:: matlab

        p = fft(g)
        p = fft(g, N)

:Description:

    The ``fft`` function transforms a time dependent function to the frequency domain.

    The function to be transformed is stored in the vector ``g``.
    Each row in ``g`` contains the value of the function at equal time intervals.
    The function represents a span :math:`-\infty \leq t \leq +\infty`; however, only the values within a typical period are specified by ``g``.

    The ``fft`` command can be used with one or two input arguments.
    If ``N`` is not specified, the number of frequencies used in the transformation is equal to the number of points in the time domain (i.e., the length of the variable ``g``), and the output will be a vector of the same size containing complex values representing the frequency content of the input signal.

    The scalar variable ``N`` can be used to specify the number of frequencies used in the Fourier transform. The size of the output vector in this case will be equal to ``N``. It should be remembered that the highest harmonic component in the time signal that can be identified by the Fourier transform corresponds to half the sampling frequency. The sampling frequency is equal to :math:`1/dt`, where :math:`dt` is the time increment of the time signal.

    The complex Fourier coefficients :math:`p(k)` are stored in the vector ``p``, and are computed according to

    .. math::

        p(k) = \sum_{j=1}^N x(j) \omega_N^{(j-1)(k-1)},

    where

    .. math::

        \omega_N = e^{-2 \pi i / N}.

    .. note::

        This is a MATLAB built-in function.

:Example:

    A sine signal with the frequency 2 Hz is sampled at :math:`dt = 0.1` during 2 seconds (20 points). The largest Fourier coefficient in the first half of ``p`` belongs to the frequency 2 Hz; the frequency of coefficient :math:`k` is :math:`(k-1)/(N\,dt)`.

    .. only:: python

        .. code-block:: python

            import numpy as np

            dt = 0.1
            t = np.arange(0.0, 2.0, dt)
            g = np.sin(2 * np.pi * 2.0 * t)

            p = np.fft.fft(g)
            freq = np.arange(len(g)) / (len(g) * dt)
            k = np.argmax(np.abs(p[:len(g) // 2]))
            print(len(p))
            print(freq[k])

        .. code-block:: none
            :caption: Output

            20
            2.0

    .. only:: matlab

        .. code-block:: matlab

            dt = 0.1;
            t = 0:dt:1.9;
            g = sin(2*pi*2.0*t);

            p = fft(g);
            freq = (0:length(g)-1) / (length(g)*dt);
            [~, k] = max(abs(p(1:length(g)/2)));
            n = length(p)
            fpeak = freq(k)

        .. code-block:: none
            :caption: Output

            n =
                20
            fpeak =
                 2
