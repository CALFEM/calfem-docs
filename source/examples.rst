********
Examples
********

The examples show how the CALFEM functions are combined into complete analyses. They are ordered from simple to more advanced, and each one builds on the steps described in the introduction. The names tell the type of analysis:

.. only:: python

    * :code:`exs_`: static analyses of springs, heat flow, bars, beams and frames,
    * :code:`exd_`: dynamic analyses of a frame: modal analysis, time stepping, a reduced system and time-varying boundary conditions,
    * :code:`exn_`: nonlinear analyses of bars and beams with geometric nonlinearity.

    New users are advised to start with :ref:`exs_spring` and :ref:`exs_bar2`.

.. only:: matlab

    * :code:`exs_`: static analyses of springs, heat flow, bars, beams and frames,
    * :code:`exd_`: dynamic analyses of a frame: modal analysis, time stepping, a reduced system and time-varying boundary conditions.

    New users are advised to start with :ref:`exs_spring_ml` and :ref:`exs_bar2_ml`.

.. only:: python

    .. include:: exs_spring.rst
    .. include:: exs_flw_temp1.rst
    .. include:: exs_bar2.rst
    .. include:: exs_bar2_l.rst
    .. include:: exs_beam1.rst
    .. include:: exs_beam2.rst
    .. include:: exs_beambar2.rst
    .. include:: exs_flw_diff2.rst
    .. include:: exd_beam2_m.rst
    .. include:: exd_beam2_t.rst
    .. include:: exd_beam2_tr.rst
    .. include:: exd_beam2_b.rst
    .. include:: exn_bar2g.rst
    .. include:: exn_beam2g.rst
    .. include:: exn_beam2g_b.rst

.. only:: matlab

    .. include:: exs_spring_ml.rst
    .. include:: exs_flw_temp1_ml.rst
    .. include:: exs_bar2_ml.rst
    .. include:: exs_bar2_l_ml.rst
    .. include:: exs_beam1_ml.rst
    .. include:: exs_beam2_ml.rst
    .. include:: exs_beambar2_ml.rst
    .. include:: exs_flw_diff2_ml.rst
    .. include:: exd_beam2_m_ml.rst
    .. include:: exd_beam2_t_ml.rst
    .. include:: exd_beam2_tr_ml.rst
    .. include:: exd_beam2_b_ml.rst

