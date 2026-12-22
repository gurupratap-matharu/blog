import logging

from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse

from trips.models import Corridor, Route


logger = logging.getLogger(__name__)


def route_detail(request: HttpRequest, route_id: int) -> HttpResponse:
    """Demo view to plot a route line with origin and destination on a map"""

    route = get_object_or_404(Route, pk=route_id)
    options = {
        "o_lat": route.origin.lat,
        "o_lon": route.origin.lon,
        "o_name": route.origin.name,
        "d_lat": route.destination.lat,
        "d_lon": route.destination.lon,
        "d_name": route.destination.name,
        "distance": f"{int(route.distance)} km",
        "duration": route.get_avg_duration_display(),
        "routeline": "ncbrEhghcJhJsO~ZlUgWda@}W_FiJzEyzBrtEwv@jlAqrAhsCyM|e@wVv[n@h[tbAvxCh@|PeuCvoB}v@p{@}Qn\eiA`zCoTt`@mVh|@}Kts@qQv~Ead@pxEir@`~DmSzl@aDd]gmCvcMm^bgDg[htEtg@pqCfKfmDbc@zlEnTtfDSr}@}eAniCuWnhBmQnk@od@fh@ez@vi@kr@hRsr@dr@_eAvxA{Dj}DoEz|@is@jyBq[jdDqUdo@`Cf_Amh@dxFgqBfsHimCvzDwKtUejBpeHgb@xnCwv@liAiHjRczAbtI{NzdBkMbPcfBdaAom@xo@yl@~mAoQbPgr@j_@iOjWmBtX~QhcCc@hUy}ExvRw~Clq^_H`Xu_@|u@}m@neC_BbhDc_CxbL_uB~gMcl@|uC}`AhoBaY`eAgN|N_]lM}NpT}I`dAas@jkDyNfUuc@`c@aV~d@yaBj_CsNx^upBd`Lr@x`@b^jtAuAbo@yJ|W{}D|bHuN|_@u{F`u]ojCnaNu_BpkJwA|a@dHfa@rvBdnC`u@dkCvU~l@rCvW{Jx`Cy{@xtGoW`fAyDtf@vExndAqpAxbCnHvuCuvIvaLoCpb@b^vaDuG~b@c}EhiGcxB|_B|HfcCup@t`Le{@rt@fT|]|MrhAkAxD`GtThfDtyXvAzx@dFxe@hRno@d`@jcDxwAftRelIvhw@uH~KafNvwJzI`HhcJdpShsAbbFbtApoBhmClhH|K|F|}Chh@ds@to@rfFn|@lrGjdFneBnXhcC_p@d~Cjf@thHlmIznAv`AnkEp`I`{BtrE`c@djAbKzI~uArl@xKrMbiD|jJ`kBneHn~JhqUt^dlBhPrOlhCdd@`C~G_s@~}Gmr@hiCsfBn`Osf@liF}yEbha@q_ChqKe~Fvyh@lA~_FmdBzjTwBn_GulQpakAqEfwV_tSzs}@mD`nGvBz`@kEj|ArBpyZ{bAvsTyrA~fMq_@lwNta@v~VbXpxI[bi@idCvnPwHfTgpBrbBalBzrEyKlLsCvSwq@l}AoaQxxUuhMzgPuzCtyIaTlmCep@|lDih@~jEekAfiEqjAxrFupTjcg@{tNzq]kvHpgPgiKphj@kEj`A`VbfDdJvOlQdJf~Ae@`QdFdK~KttB|lJ[bXkKvTcpBxfA_KdW{@nZxaPvhuAjpCtxR}EbfAk{Cfg`@yGdUlAjSmFfq@ySjwAkeAraDcFvi@|tBxlf@bq@b}Lv[xiCr{AfiHjUjfBv[z}A|JrSbl@~i@|E~QGrQqh@nfFqMvr@s`AjmIeqA~}G_nCtdHulAzvEuQdaAk}AfqGibEtnHcqBrpL}uEvrMsbCd|DwuAvyC_fAtmEmbD~`KsvIhnLgpJh~Q{eBdgHitCneNyLrZehBnqC{JlXcp@x|E_i@`vBqIpMgRxsAwHdBxDhLeMxx@uIt[_GnCnC`MeC~N{dBlzGaVlc@mbFrqFoIvWm@d}@}GnV}wCzsEmnCdoDwVp|Ayo@lmBwCbhBmEba@{ByA`CyLwHdA",
    }
    ctx = {"route": route, "options": options}
    return TemplateResponse(request, "routes.html", ctx)
