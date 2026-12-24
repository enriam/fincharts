returns_by_year_desc = {
    "ES": "Esta gráfica muestra las rentabilidades anuales de la serie suministrada.",
    "EN": "This chart shows the annual returns in the supplied series.",
}
returns_distribution_desc = {
    "ES": """
    Las barras muestran el porcentaje de años en cada intervalo de rentabilidad.
    El resumen indica el número de años y el porcentaje con rentabilidad
    negativa o igual o superior a cero.
    """,
    "EN": """
    The bars show the percentage of years in each return range. The summary
    gives the number of annual returns and the shares below and at or above zero.
    """,
}
rolling_cagr_desc = {
    "ES": """
    ¿Cuántos años tienes pensado mantener tu cartera? Estas son las
    rentabilidades anualizadas que se obtuvieron en función del año
    de inicio de la inversión.
    """,
    # ---
    "EN": """
    For how long do you think you will be holding your portfolio? These are
    the returns investors obtained depending on the investment starting year.
    """,
}
drawdowns_desc = {
    "ES": """
    ¿Cuánto dolor financiero puedes soportar? ¿Y durante cuánto tiempo?
    A esto se han enfrentado los inversores de esta cartera.

    En la vista "Años invertidos" cada línea representa un año de comienzo
    de la inversión, y muestra la profundidad y la duración del máximo
    drawdown. En la vista "Año de inicio" puede ver estos datos para cada
    año de comienzo de la inversión.

    Para medir el dolor utilizamos el
    [Ulcer Index](https://www.tangotools.com/ui/ui.htm),
    que tiene en cuenta tanto las pérdidas como la duración de las mismas.

    La duración se cuenta desde el primer cierre anual por debajo del capital
    inicial e incluye el año en que la inversión vuelve a igualar o superar
    ese capital al cierre, tras la última pérdida. Las recuperaciones
    temporales no reinician el cómputo. Si la inversión sigue en pérdidas
    al final de la serie, solo se cuenta hasta el último cierre observado.
    Si ningún cierre anual queda por debajo del capital inicial, la duración
    es cero.
    """,
    # ---
    "EN": """
    How much financial pain can you bear? And for how long? This is what
    investors have faced with this portfolio.

    In the "Years Invested" view each line represents the drawdown of one
    starting year without specifying which, and shows the depth as well as
    the length of such drawdown. In the "Start Year" view you can see the
    same info by each starting year.

    To measure this pain, we use the
    [Ulcer Index](https://www.tangotools.com/ui/ui.htm),
    which takes into account both the losses and their duration.

    Duration runs from the first year-end below the initial investment
    through the first year-end back at or above that amount after the last
    loss. Temporary recoveries do not restart the count. If the investment
    is still below its initial value at the end of the series, the count
    stops at the last observed year-end. If the investment never ends a
    year below its initial value, duration is zero.
    """,
}
deviation_from_avg_desc = {
    "ES": """
    A menudo utilizamos la rentabilidad anualizada (ó CAGR) de una cartera
    para hacernos una idea aproximada de lo que podemos ganar con una
    inversión. Pero, ¿hasta qué punto es fiable esa expectativa?

    En la gráfica, la línea recta más gruesa muestra el crecimiento de la
    cartera a partir de la rentabilidad anualizada de largo plazo.
    ¿Cuál es esa CAGR de largo plazo? La que puedes ver en la gráfica
    "Mapa CAGR", expandida al máximo y mostrando datos, al final de la
    primera fila. En aquella gráfica el dato aparece redondeado por
    cuestiones de espacio, pero en esta lo puedes ver con más precisión.

    Con el selector de años ajustamos la duración que desearíamos para
    nuestra inversión, y en la gráfica podemos ver todas las inversiones
    que han cumplido al menos ese número de años, y cuánto se han desviado
    del crecimiento calculado con la CAGR de largo plazo.

    Nota: la escala logarítmica en el eje Y es para representar el crecimiento
    CAGR como una línea recta, así visualizamos de manera más natural las
    desviaciones.
    """,
    # ---
    "EN": """
    We often use the annualized return (or CAGR) of a portfolio to get an
    approximate idea of what we can earn from an investment. But how reliable
    is that expectation?

    In the graph, the thicker straight line shows the portfolio's growth
    based on the long-term annualized return. What is that long-term CAGR?
    The one you can see in the "CAGR Map" chart, expanded to the maximum
    and data display enabled, at the end of the first row. In that chart,
    the figure is rounded for space reasons, but in this one, you can see
    its value with a higher accuracy.

    With the year selector, we adjust the duration we would like for our
    investment, and in the chart, we can see all the investments that have
    lasted at least those many years and how much they have deviated from
    the growth as calculated using the long-term CAGR.

    Note: The logarithmic scale on the Y-axis is used to represent the CAGR
    growth as a straight line, allowing us to more naturally visualize the
    deviations.
    """,
}
cagr_map_desc = {
    "ES": """
    Parafraseando a *El Señor de los Anillos*, este sería "... un gráfico para
    gobernarlos a todos". El Mapa CAGR es la visualización más completa, el
    mapa topográfico de una cartera de inversión.

    La primera columna nos indica las rentabilidades que obtuvo la
    cartera cada año. Si nos movemos hacia la derecha vamos viendo la
    evolución de la CAGR según los años de duración de la inversión.

    Si queremos ver qué rentabilidades anualizadas dio la cartera, para cada
    año de inicio, al cabo de un cierto número de años, lo tenemos indicado
    en las columnas.

    Volviendo a las filas, las casillas de color rojo nos indican los
    drawdowns. Podemos ver tanto la pérdida máxima como la duración de cada
    racha de pérdidas.

    Pero quizás, la potencia visual de esta gráfica se manifiesta de forma
    óptima al verla de forma global, sin datos, simplemente con la intensidad
    de los rojos y azules. Ahí podemos percibir, de un vistazo, el carácter
    de una cartera de inversión: resistencia o sensibilidad a diferentes
    contextos económicos, velocidad de recuperación tras un bache, capacidad
    de aprovechar los vientos favorables...
    """,
    # ---
    "EN": """
    Paraphrasing *The Lord of the Rings*, I would say this is "...one chart to
    rule them all". The CAGR Map is the most comprehensive visualization of
    all, the topographic map of an investment portfolio.

    The first column shows us the returns the portfolio achieved each year.
    As we move to the right, we see the evolution of the CAGR as the number
    of years invested increases.

    If we want to see the annualized returns of the portfolio for each
    starting year and after a certain number of years invested, this is
    shown in each column.

    Back to the rows and the red cells indicate drawdowns. We can see both
    the loss and duration of the drawdowns.

    But perhaps the true visual power of this chart is best appreciated when
    viewed globally, without focusing on specific data, but rather on the
    intensity of the reds and blues. Here, we can perceive, at a glance, the
    character of an investment portfolio: its resilience or sensitivity to
    different economic contexts, the speed of recovery after a downturn, and
    its ability to take advantage of favorable winds...
    """,
}
portfolio_growth_desc = {
    "ES": """
    Esta gráfica muestra el crecimiento del capital inicial durante el plazo
    seleccionado. Si hay aportaciones anuales, se incorporan al inicio de
    cada año a partir del segundo y participan en la rentabilidad de ese año.
    Se muestran solo las inversiones que han tenido una duración igual o
    mayor a la seleccionada.

    Jugando con los años de inversión, el capital con el que empezaríamos
    y las aportaciones anuales que podríamos hacer, nos podemos hacer una
    idea de la capacidad de crecimiento de la cartera y generarnos unas
    expectativas realistas.
    """,
    # ---
    "EN": """
    This chart shows how the initial capital grows over the selected horizon.
    Optional annual contributions are added at the start of each year from
    year two and earn that year's return. All investments
    with a duration of at least the selected number of years are displayed.

    Playing with the investment years, the capital we would start with and
    the annual contributions we could make, we can generate more realistic
    expectations about the potential growth of this portfolio.
    """,
}
invest_target_desc = {
    "ES": """
    Esta es otra forma de generarnos expectativas realistas con una cartera.
    Partiendo de un capital inicial y unas aportaciones anuales, en vez de
    seleccionar el número de años de duración de la inversión para ver qué
    valor podría alcanzar (gráfica "Potencial de crecimiento"), ahora vamos
    a establecer como objetivo un valor, y estudiaremos en cuántos años sería
    realista alcanzarlo.

    Hay dos formas de visualizar la información: por año de inicio, viendo
    cómo ha variado, para cada año de inicio, el tiempo necesario para
    conseguir el objetivo, y por años invertido viendo todas las líneas de
    evolución de las inversiones superpuestas.

    En ambas vistas, **N** cuenta los años de inicio para los que la cartera
    alcanzó o superó el objetivo. Si el capital inicial ya lo alcanza,
    el tiempo transcurrido es cero.
    """,
    # ---
    "EN": """
    This is another way to set realistic expectations with a portfolio.
    Starting with an initial capital and annual contributions, now instead
    of selecting the number of years for the investment to find the final
    value it could reach (as in the "Growth Potential" chart), we will
    set a target value and then study how many years it would realistically
    take to achieve it.

    There are two ways to visualize the information: by the starting year,
    showing how the time needed to reach the target has varied for each
    starting year, and by years invested, where all the evolution lines for
    the investments are overlaid in the chart.

    In both views, **N** counts the start years for which the portfolio
    reached or exceeded the target. If the initial capital already meets
    the target, the elapsed time is zero.
    """,
}
withdrawal_rates_desc = {
    "ES": """
    La tasa de retirada (TR) es el porcentaje del valor inicial de la
    cartera que se retira al inicio del primer año. Las retiradas
    posteriores también se hacen al inicio de cada año.

    El cálculo tiene en cuenta la duración de la jubilación (por ejemplo, 40
    años) y el porcentaje del capital inicial que se desea conservar al
    final de ese periodo, que puede ser cero.

    Con rentabilidades ajustadas por inflación, las retiradas anuales
    mantienen el poder adquisitivo de la primera retirada. En euros
    corrientes, esto equivale a actualizar cada año el importe inicial de la
    retirada según la inflación acumulada desde el comienzo de la
    jubilación. El capital que se desea conservar al final del periodo
    también se expresa en términos del poder adquisitivo inicial.

    Con rentabilidades nominales, el importe de la retirada se mantiene
    constante en términos nominales. El capital que se desea conservar
    también se expresa en términos nominales.

    **Ejemplo.** Con un capital inicial de 500.000 € y una TR del 4 %, la
    primera retirada es de 20.000 €. Si la inflación anual es del 3 %, las
    retiradas evolucionan así, en euros corrientes redondeados al euro más
    cercano.

    | Año | Importe nominal constante | Poder adquisitivo constante |
    | ---: | ---: | ---: |
    | 1 | 20.000 € | 20.000 € |
    | 2 | 20.000 € | 20.600 € |
    | 3 | 20.000 € | 21.218 € |
    | 10 | 20.000 € | 26.095 € |
    | 20 | 20.000 € | 35.070 € |
    | 30 | 20.000 € | 47.131 € |

    Para construir la gráfica de las Tasas de Retirada utilizaremos
    inversiones que tengan 15 o más años, pues hay evidencia histórica
    de que esos primeros 15 años son determinantes en la TR resultante
    [What Returns Are Safe Withdrawal Rates REALLY Based Upon](https://www.kitces.com/blog/what-returns-are-safe-withdrawal-rates-really-based-upon/)

    Además, necesitamos hacer proyecciones a futuro para ver la posible
    evolución, hasta cubrir todo el periodo de jubilación, de las inversiones
    que llevan en marcha menos de esos años. Para hacer la proyección
    necesitamos las rentabilidades futuras de una inversión, algo que es
    imposible de adivinar. Pero sí tenemos un dato que nos puede dar una
    aproximación bastante realista: la CAGR de largo plazo.

    Ese es el método utilizado en Portfolio Charts, cuya detallada explicación
    puedes leer en este artículo:
    [How to Harness the Flowing Nature of Withdrawal Rates Math](https://portfoliocharts.com/2024/03/15/how-to-harness-the-flowing-nature-of-withdrawal-rate-math/)

    En la vista "Año de inicio", las barras con patrón de rayas
    representan las tasas de retirada estimados con la CAGR de largo plazo.
    En la gráfica "Años invertidos" la línea continua representa datos observados
    y la discontínua datos estimados.
    """,
    # ---
    "EN": """
    The withdrawal rate (WR) is the percentage of the initial portfolio
    value withdrawn at the start of the first year. Each subsequent
    withdrawal also takes place at the start of the year.

    The calculation takes into account the length of retirement (for
    example, 40 years) and the percentage of initial capital you want to
    preserve at the end of that period, which can be zero.

    With inflation-adjusted returns, annual withdrawals maintain the
    purchasing power of the first withdrawal. In current euros, this means
    adjusting the first withdrawal each year for cumulative inflation since
    retirement began. The target ending balance is also expressed in terms
    of the initial capital's purchasing power.

    With nominal returns, the withdrawal amount stays fixed in nominal
    terms. The target ending balance is also nominal.

    **Example.** With an initial portfolio of €500,000 and a 4% withdrawal
    rate, the first withdrawal is €20,000. The table shows withdrawals in
    current euros, rounded to the nearest euro, assuming 3% annual
    inflation.

    | Year | Fixed nominal amount | Constant purchasing power |
    | ---: | ---: | ---: |
    | 1 | €20,000 | €20,000 |
    | 2 | €20,000 | €20,600 |
    | 3 | €20,000 | €21,218 |
    | 10 | €20,000 | €26,095 |
    | 20 | €20,000 | €35,070 |
    | 30 | €20,000 | €47,131 |

    To build the Withdrawal Rates chart, we will use investments that have
    been in place for 15 or more years, as there is historical evidence
    that those first 15 years are determinant in the performance of the
    resulting WR.
    [What Returns Are Safe Withdrawal Rates REALLY Based Upon](https://www.kitces.com/blog/what-returns-are-safe-withdrawal-rates-really-based-upon/)

    Additionally, we need to make future projections to estimate the
    possible evolution of some investments that have not yet lasted the whole
    retirement period. To do the projection, we need the future returns
    of an investment, which is impossible to predict. However, we do have
    one metric that can provide a fairly realistic estimate: the long-term
    **CAGR**.

    This is the method used by Portfolio Charts and which I have followed. You
    can read a detailed explanation in this article:
    [How to Harness the Flowing Nature of Withdrawal Rates Math](https://portfoliocharts.com/2024/03/15/how-to-harness-the-flowing-nature-of-withdrawal-rate-math/)

    Within the view by *Start Year*, hatched bars represent estimations
    based on the long-term CAGR. In the view by *Years Invested*, the solid
    lines represent observed data and the dashed lines estimated data.
    """,
}

country_info = {
    "ES": """
    La aplicación prepara la serie de rentabilidades según el país y las
    opciones de divisa seleccionadas. Las gráficas utilizan esa serie.
    """,
    # ---
    "EN": """
    The application prepares the return series using the selected country
    and currency settings. The charts use that series.
    """,
}
