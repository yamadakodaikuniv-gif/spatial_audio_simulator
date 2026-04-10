#UIの設置
import streamlit as st
import numpy as np
import math as mt
import plotly.graph_objects as go
import os

target_points={"(0,0)":(0,0),"(30,0)":(30,0),"(60,0)":(60,0),"(90,0)":(90,0),
               "(120,0)":(120,0),"(150,0)":(150,0),
               "(-30,0)":(-30,0),"(-60,0)":(-60,0),"(-90,0)":(-90,0),
               "(-120,0)":(-120,0),"(-150,0)":(-150,0),"(-180,0)":(-180,0)
}

if "selected_point" not in st.session_state:
    st.session_state.selected_point="(0,0)"

cols=st.columns(3)
for i, name in enumerate(target_points.keys()):
    with cols[i % 3]:
        if st.button(name, use_container_width=True):
            st.session_state.selected_point=name

selected_name=st.session_state.selected_point
Azimuth, Elevation = target_points[selected_name]
r=1.0

x_list=[]
y_list=[]
z_list=[]
custom_data=[]

for name, (az, el) in target_points.items():
    a_rad=mt.radians(az)
    e_rad=mt.radians(el)

    pt_x=r*mt.cos(e_rad)*mt.sin(a_rad)
    pt_y=r*mt.cos(e_rad)*mt.cos(a_rad)
    pt_z=r*mt.sin(e_rad)

    x_list.append(pt_x)
    y_list.append(pt_y)
    z_list.append(pt_z)

#極座標から直交座標に変換
az_rad=mt.radians(Azimuth)
el_rad=mt.radians(Elevation)

x=r*mt.cos(el_rad)*mt.sin(az_rad)
y=r*mt.cos(el_rad)*mt.cos(az_rad)
z=r*mt.sin(el_rad)


#球面メッシュのデータ
u=np.linspace(-np.pi,np.pi,30)
v=np.linspace(-np.pi/2,np.pi/2,15)
u,v=np.meshgrid(u,v)

mesh_x = r * np.cos(v) * np.sin(u)
mesh_y = r * np.cos(v) * np.cos(u)
mesh_z = r * np.sin(v)

#3Dグラフ描画
fig=go.Figure(data=[go.Scatter3d(x=[0], y=[0], z=[0], 
                                 mode='markers',
                                 marker=dict(size=25, color='#ffcc99'), 
                                 name='被験者の頭部'),
                    go.Scatter3d(x=[0], y=[0.15], z=[0], 
                                 mode='markers', 
                                 marker=dict(size=8, color='#ff9966'), 
                                 showlegend=False),
                    go.Scatter3d(x=[0.13, -0.13], y=[0, 0], z=[0, 0], 
                                 mode='markers', 
                                 marker=dict(size=10, color='#ffcc99'), 
                                 showlegend=False),
                    go.Scatter3d(x=[0.05, -0.05], y=[0.13, 0.13], z=[0.05, 0.05], 
                                 mode='markers', 
                                 marker=dict(size=5, color='black'), 
                                 showlegend=False),

                    go.Scatter3d(x=[x],y=[y],z=[z],mode='markers',
                                 marker=dict(size=10,color='red'),name='音像位置',uid='source'),

                    go.Surface(x=mesh_x,y=mesh_y,z=mesh_z,
                               opacity=0.1,showscale=False,colorscale='Blues',uid='mesh'),

                    go.Scatter3d(x=x_list, y=y_list, z=z_list,
                                 customdata=custom_data,
                                 mode='markers',
                                 marker=dict(size=5, color='gray', opacity=0.5),
                                 name='候補点'),
                                 
                    go.Scatter3d(x=[-1.2, 1.2], y=[0, 0], z=[0, 0], 
                                 mode='lines', 
                                 line=dict(color='red', width=4), 
                                 name='X軸(左右)'),
                    go.Scatter3d(x=[0, 0], y=[-1.2, 1.2], z=[0, 0], 
                                 mode='lines', 
                                 line=dict(color='green', width=4), 
                                 name='Y軸(正面)'),
                    go.Scatter3d(x=[0, 0], y=[0, 0], z=[-1.2, 1.2], 
                                 mode='lines', 
                                 line=dict(color='blue', width=4), 
                                 name='Z軸(上下)'),
                               ])

initial_camera=dict(
    up=dict(x=0, y=0, z=1),
    center=dict(x=0, y=0, z=0),
    eye=dict(x=0.8, y=-2.0, z=1.5)
)

fig.update_layout(
    scene=dict(
        xaxis=dict(range=[-1.2, 1.2], autorange=False), 
        yaxis=dict(range=[-1.2, 1.2], autorange=False),
        zaxis=dict(range=[-1.2, 1.2], autorange=False),
        aspectmode='cube', 
        camera=initial_camera,
        uirevision='constant'
    ),
    uirevision='constant',
    width=700,
    height=700,
    margin=dict(l=0, r=0, b=0, t=30) 
)

plot_config={'scrollZoom':False,'displayModeBar':False}

st.plotly_chart(fig, theme=None, config=plot_config)


#音声生成
#角度の変換
file_az=Azimuth
if Azimuth<0:
    file_az=abs(Azimuth)
elif Azimuth>0:
    file_az=360-Azimuth

azstr=f"{file_az:03d}"

filename=f"ex1_RIEC_hrir_subject_055_{azstr}.wav"
st.write(f"再生準備完了:`{filename}`")

if os.path.exists(filename):
    st.audio(filename)
else:
    st.error("ファイルが見つかりません！同じフォルダにWAVファイルをおいてください")

