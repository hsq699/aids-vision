from pyecharts.charts import Pie, Grid, Line
import numpy as np
from django.core.files.storage import FileSystemStorage
from .predict_cd4 import cd4_prediction
from .predict_virus import virus_prediction
from django.http import HttpResponse
from .forms import UploadFileForm
from pyecharts import options as opts
from django.shortcuts import render, redirect
from django.conf import settings
import hashlib
from .models import User


def welcome(request):
    try:
        username = request.session['username']
    except KeyError:
        username = None
    return render(request, "welcome.html", context={
        "username": username
    })


def login(request):
    method = request.method

    if method == "GET":
        return render(request, "user/login.html")

    elif method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = User.objects.get(username=username)
            res = password + settings.SECRET_KEY
            password = hashlib.md5(res.encode("utf-8")).hexdigest()

            if password == user.password:
                return render(request, "aidsview.html")
            else:
                html = "<div><h1>密码错误，请重新输入密码</h1><div><a href=''>重新登录</a></div></div>"
                return HttpResponse(html)

        except User.DoesNotExist:
            html = "<div><h1>用户不存在!请先注册</h1><div><a href='register/'> 前往注册</a></div></div>"
            return HttpResponse(html)


def register(request):
    if request.method == "GET":
        return render(request, "user/register.html")
    elif request.method == "POST":
        username = request.POST.get("username")
        existing_users = User.objects.filter(username=username)

        if existing_users:
            html = "<div><h1>用户名被占用，请更换！</h1><div><a href=''> 重新注册</a></div></div>"
            return HttpResponse(html)

        password = request.POST.get("password")
        salted_password = password + settings.SECRET_KEY
        hashed_password = hashlib.md5(salted_password.encode("utf-8")).hexdigest()

        email = request.POST.get("email")

        User.objects.create(username=username, password=hashed_password, email=email)

        return redirect('http://localhost:8000/')


def beijing_view(request):
    return render(request, 'beijing.html')


def tianjin_view(request):
    return render(request, 'tianjin.html')


def hebei_view(request):
    return render(request, 'hebei.html')


def shanxi_view(request):
    return render(request, 'shanxi.html')


def neimenggu_view(request):
    return render(request, 'neimenggu.html')


def liaoning_view(request):
    return render(request, 'liaoning.html')


def jilin_view(request):
    return render(request, 'jinling.html')


def heilongjiang_view(request):
    return render(request, 'heilongjiang.html')


def shanghai_view(request):
    return render(request, 'shanghai.html')


def jiangsu_view(request):
    return render(request, 'jiangsu.html')


def zhejiang_view(request):
    return render(request, 'zhejiang.html')


def anhui_view(request):
    return render(request, 'anhui.html')


def fujian_view(request):
    return render(request, 'fujian.html')


def jiangxi_view(request):
    return render(request, 'jiangxi.html')


def shandong_view(request):
    return render(request, 'shandong.html')


def henan_view(request):
    return render(request, 'henan.html')


def hubei_view(request):
    return render(request, 'hubei.html')


def hunan_view(request):
    return render(request, 'hunan.html')


def guangdong_view(request):
    return render(request, 'guangdong.html')


def guangxi_view(request):
    return render(request, 'guangxi.html')


def hainan_view(request):
    return render(request, 'hainan.html')


def chongqing_view(request):
    return render(request, 'chongqing.html')


def sichuan_view(request):
    return render(request, 'sichuan.html')


def guizhou_view(request):
    return render(request, 'guizhou.html')


def yunnan_view(request):
    return render(request, 'yunnan.html')


def xizang_view(request):
    return render(request, 'xizang.html')


def shanxi2_view(request):
    return render(request, 'shanxi2.html')


def gansu_view(request):
    return render(request, 'gansu.html')


def qinghai_view(request):
    return render(request, 'qinghai.html')


def ningxia_view(request):
    return render(request, 'ningxia.html')


def xinjiang_view(request):
    return render(request, 'xinjiang.html')


def predictmap(request):
    return render(request, 'predictmap.html')


def hivview(request):
    return render(request, 'hivview.html')


def aidsview(request):
    return render(request, 'aidsview.html')


def index(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            fs = FileSystemStorage()
            filename = fs.save(file.name, file)
            uploaded_file_path = fs.path(filename)

            predicted_cd4_count = cd4_prediction(uploaded_file_path)
            predicted_virus_loads_inverse, predicted_responder_statuses = virus_prediction(uploaded_file_path)

            print(f"病毒载量列表：{predicted_virus_loads_inverse}")
            print(f"好转列表：{predicted_responder_statuses}")
            # 统计0和1的数量
            count_0 = np.sum(predicted_responder_statuses == 0)
            count_1 = np.sum(predicted_responder_statuses == 1)
            # count_1 = predicted_responder_statuses.count(1)
            # print(count_1)
            # print(count_0)
            # 计算占比
            total_count = len(predicted_responder_statuses)
            percentage_0 = (count_0 / total_count) * 100 if total_count else 0
            percentage_1 = (count_1 / total_count) * 100 if total_count else 0

            line_virus = Line()
            line_virus.add_xaxis(list(range(len(predicted_virus_loads_inverse))))
            line_virus.add_yaxis(
                "病毒载量预测",
                predicted_virus_loads_inverse.tolist(),
                color="#05fff3",
                label_opts=opts.LabelOpts(is_show=False),
            )
            line_virus.set_global_opts(
                # xaxis_opts=opts.AxisOpts(type_="category", name='患者ID'),  # 明确指定x轴为分类轴
                title_opts=opts.TitleOpts(
                    title="预测的病毒载量折线图",
                    subtitle="",
                    pos_left="center",
                    pos_top="4%",
                    title_textstyle_opts=opts.TextStyleOpts(
                        font_size=18,
                        color="#6ed0e7"
                    ),
                ),
                # 添加数据区域缩放组件
                datazoom_opts=[
                    opts.DataZoomOpts(
                        is_show=True,  # 是否显示组件
                        type_="slider",  # 这个 dataZoom 组件是 slider 型 dataZoom 组件
                    ),
                    opts.DataZoomOpts(
                        is_show=True,  # 是否显示组件
                        type_="inside",  # 这个 dataZoom 组件是 inside 型 dataZoom 组件
                    ),
                ],
                toolbox_opts=opts.ToolboxOpts(
                    is_show=True,  # 是否显示工具箱
                    pos_left="65%",  # 工具箱位置，可以是 'left', 'right', 'center'
                    pos_top="top",  # 工具箱位置，可以是 'top', 'bottom'
                    feature=opts.ToolBoxFeatureOpts(
                        # 保存图片功能
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(title='保存为图片', type_='png',
                                                                         pixel_ratio=2),
                        # 数据视图功能
                        data_view=opts.ToolBoxFeatureDataViewOpts(title='数据视图', lang='zh-CN'),
                        # 图表类型切换功能，这里只允许切换到折线图
                        magic_type=opts.ToolBoxFeatureMagicTypeOpts(type_=['line', "bar", "pie"]),
                        # 数据区域缩放功能，这里设置为内置型缩放
                        data_zoom=opts.ToolBoxFeatureDataZoomOpts(),
                        # 图表还原功能
                        restore=opts.ToolBoxFeatureRestoreOpts(title='还原')
                    )
                ),
                tooltip_opts=opts.TooltipOpts(
                    trigger="axis",
                    axis_pointer_type="cross"
                ),
                xaxis_opts=opts.AxisOpts(  # 设置X轴样式
                    type_="category", name='患者ID',
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(
                            color="#39f9ba"
                        )
                    ),
                    splitline_opts=opts.SplitLineOpts(is_show=False)
                ),
                yaxis_opts=opts.AxisOpts(
                    name="预测的病毒载量",
                    type_="value",
                    position="left",
                    # offset=80,
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#00BFFF")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value}"),
                    splitline_opts=opts.SplitLineOpts(is_show=False)
                ),
                legend_opts=opts.LegendOpts(
                    is_show=True,
                    pos_top="10%",
                    textstyle_opts=opts.TextStyleOpts(
                        color="write"
                    )
                ),
            )
            grid1 = (
                Grid()
                .add(
                    line_virus,
                    opts.GridOpts(
                        pos_left="20%",
                        pos_right="20%",
                        pos_bottom="15%",
                        pos_top="20%"),
                    is_control_axis_index=True)
            )
            print(f"病毒载量列表.tolist：{predicted_virus_loads_inverse.tolist()}")

            line_cd4 = Line()
            line_cd4.add_xaxis(list(range(1, len(predicted_cd4_count) + 1)))  # 使用从1开始的患者ID作为x轴标签
            line_cd4.add_yaxis(
                "患者CD4计数",
                predicted_cd4_count.tolist(),
                color="#ff9999",  # 假设你想更改颜色为粉色
                label_opts=opts.LabelOpts(is_show=False, position="top"),  # 显示标签，并放在折线图上方
                linestyle_opts=opts.LineStyleOpts(width=2)
            )
            line_cd4.set_global_opts(
                # xaxis_opts=opts.AxisOpts(type_="category", name='患者ID'),  # 明确指定x轴为分类轴
                title_opts=opts.TitleOpts(
                    title="患者CD4计数折线图",
                    subtitle="",
                    pos_left="center",
                    pos_top="4%",
                    title_textstyle_opts=opts.TextStyleOpts(
                        font_size=18,
                        color="#6ed0e7"
                    ),
                ),
                yaxis_opts=opts.AxisOpts(
                    name="患者CD4计数",
                    type_="value",
                    position="left",
                    # offset=80,
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#00BFFF")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value}"),
                    splitline_opts=opts.SplitLineOpts(is_show=False)
                ),
                # 添加数据区域缩放组件
                datazoom_opts=[
                    opts.DataZoomOpts(
                        is_show=True,  # 是否显示组件
                        type_="slider",  # 这个 dataZoom 组件是 slider 型 dataZoom 组件
                    ),
                    opts.DataZoomOpts(
                        is_show=True,  # 是否显示组件
                        type_="inside",  # 这个 dataZoom 组件是 inside 型 dataZoom 组件
                    ),
                ],
                toolbox_opts=opts.ToolboxOpts(
                    is_show=True,  # 是否显示工具箱
                    pos_left="65%",  # 工具箱位置，可以是 'left', 'right', 'center'
                    pos_top="top",  # 工具箱位置，可以是 'top', 'bottom'
                    feature=opts.ToolBoxFeatureOpts(
                        # 保存图片功能
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(title='保存为图片', type_='png',
                                                                         pixel_ratio=2),
                        # 数据视图功能
                        data_view=opts.ToolBoxFeatureDataViewOpts(title='数据视图', lang='zh-CN'),
                        # 图表类型切换功能，这里只允许切换到折线图
                        magic_type=opts.ToolBoxFeatureMagicTypeOpts(type_=['line', "bar", "pie"]),
                        # 数据区域缩放功能，这里设置为内置型缩放
                        data_zoom=opts.ToolBoxFeatureDataZoomOpts(),
                        # 图表还原功能
                        restore=opts.ToolBoxFeatureRestoreOpts(title='还原')
                    )
                ),
                tooltip_opts=opts.TooltipOpts(
                    trigger="axis",
                    axis_pointer_type="cross"
                ),
                xaxis_opts=opts.AxisOpts(  # 设置X轴样式
                    type_="category", name='患者ID',
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(
                            color="#39f9ba"
                        )
                    ),
                    splitline_opts=opts.SplitLineOpts(is_show=False)
                ),
                legend_opts=opts.LegendOpts(
                    is_show=True,
                    pos_top="10%",
                    textstyle_opts=opts.TextStyleOpts(
                        color="write"
                    )
                ),
            )
            # print(f"predicted_cd4_count\n{list(range(len(predicted_cd4_count)))}")
            grid2 = (
                Grid()
                .add(
                    line_cd4,
                    opts.GridOpts(
                        pos_left="20%",
                        pos_right="20%",
                        pos_bottom="15%",
                        pos_top="20%"),
                    is_control_axis_index=True)
            )

            # 创建饼图
            pie = (
                Pie()
                .add(
                    "预计患者的好转情况",
                    data_pair=[("好转", percentage_1), ("未好转", percentage_0)],
                    radius=["30%", "70%"],
                    center=["50%", "50%"],
                    itemstyle_opts=opts.ItemStyleOpts(
                        border_width=1, border_color="rgba(0,0,0,0.3)"))
                .set_global_opts(
                    title_opts=opts.TitleOpts(
                        title="患者的响应状态",
                        subtitle="",
                        pos_left="center",
                        pos_top="2%",
                        title_textstyle_opts=opts.TextStyleOpts(
                            font_size=18, color="#6ed0e7"
                        ),
                    ),
                    legend_opts=opts.LegendOpts(
                        is_show=True,
                        pos_left="100px",
                        pos_top="center",
                        orient="vertical",  # 将图例设置为纵向排列
                        textstyle_opts=opts.TextStyleOpts(color="#39d5f9"),
                    ),
                    tooltip_opts=opts.TooltipOpts(
                        is_show=True,
                        trigger="item",
                        formatter="{b}: {c}人"
                    ),
                )
            )
            pie.set_colors(
                ['#f1c96f', '#f17b6f', '#f1ef6f'])

            grid3 = (
                Grid()
                .add(
                    pie,
                    opts.GridOpts(
                        pos_left="10%",
                        pos_right="20%",
                        pos_bottom="15%",
                        pos_top="20%"
                    ),
                    is_control_axis_index=True)
            )

            patient_info_list = []
            for idx, (cd4_count, virus_load, responder) in enumerate(
                    zip(predicted_cd4_count, predicted_virus_loads_inverse, predicted_responder_statuses)):
                patient_info = {
                    'patient_id': idx + 1,  # 患者ID
                    'predicted_cd4_count': cd4_count,
                    'predicted_virus_loads_inverse': virus_load,
                    'predicted_responder_statuses': responder,
                }
                print(f"cd4_count{cd4_count[:10]}")
                print(f"virus_load{virus_load[:10]}")
                print(f"responder{responder[:10]}")
                patient_info_list.append(patient_info)
            print(f"patient_info_list{patient_info_list[:10]}")

            # 将图表渲染为HTML字符串
            line_virus_html = grid1.render_embed()
            line_cd4_html = grid2.render_embed()  # 新增变量来保存CD4计数的折线图HTML
            pie_html = grid3.render_embed()

            # 将图表HTML传递给模板
            context = {'form': form,
                       'virus_chart_html': line_virus_html,
                       'cd4_chart_html': line_cd4_html,
                       'pie_html': pie_html,
                       'patient_info_list': patient_info_list,
                       }
            return render(request, 'predict.html', context)
    else:
        form = UploadFileForm()
        context = {'form': form}
        return render(request, 'predict.html', context)
