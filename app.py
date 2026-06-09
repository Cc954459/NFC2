from flask import Flask, send_file, render_template_string
import os

app = Flask(__name__)

# 音频文件存放目录（请把 mp3 文件放在这个文件夹里）
AUDIO_FOLDER = 'audio'

# 简易 HTML 页面模板（自动播放 + 降级点击按钮）
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <title>NFC 音频播放器</title>
    <style>
        body {
            background: #f0f2f5;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
        }
        .card {
            background: white;
            border-radius: 32px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            padding: 30px 20px 40px;
            text-align: center;
            width: 100%;
            max-width: 400px;
        }
        button {
            background: #007aff;
            border: none;
            color: white;
            font-size: 1.5rem;
            font-weight: 600;
            padding: 16px 32px;
            border-radius: 60px;
            width: 80%;
            margin: 20px auto;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(0,122,255,0.3);
            transition: 0.2s;
        }
        button:active { transform: scale(0.96); background: #005fc1; }
        .status {
            margin-top: 20px;
            font-size: 0.9rem;
            color: #666;
        }
        .auto-tip {
            background: #e9ecef;
            border-radius: 20px;
            padding: 8px 16px;
            font-size: 0.8rem;
            color: #495057;
            margin-top: 20px;
        }
    </style>
</head>
<body>
<div class="card">
    <h2>🎵 NFC 音频</h2>
    <button id="playBtn">▶ 点击播放</button>
    <div class="status" id="statusMsg">准备就绪</div>
    <div class="auto-tip">
        ℹ️ 由于浏览器安全限制，需要您手动点击播放。<br>
        碰一下 NFC 打开本页面后，按一下按钮即可收听。
    </div>
</div>
<script>
    // 音频文件由后端动态传入
    var audioUrl = "{{ audio_url }}";
    var audio = new Audio(audioUrl);
    audio.preload = "auto";

    // 尝试自动播放（会被浏览器阻止，但部分安卓 WebView 偶尔成功）
    audio.play().then(() => {
        document.getElementById('statusMsg').innerHTML = '✅ 正在播放...';
        document.getElementById('playBtn').style.display = 'none';
    }).catch(e => {
        console.log('自动播放被阻止，需要用户点击');
        document.getElementById('statusMsg').innerHTML = '⏸ 点击下方按钮播放';
    });

    // 按钮点击播放
    document.getElementById('playBtn').onclick = function() {
        audio.play().then(() => {
            this.style.display = 'none';
            document.getElementById('statusMsg').innerHTML = '🎶 正在播放...';
        }).catch(err => {
            document.getElementById('statusMsg').innerHTML = '❌ 播放失败: ' + err.message;
        });
    };
</script>
</body>
</html>
'''

@app.route('/')
def index():
    # 默认播放 audio 文件夹下的第一个 mp3 文件（或者你可以固定文件名）
    audio_file = None
    if os.path.exists(AUDIO_FOLDER):
        files = [f for f in os.listdir(AUDIO_FOLDER) if f.endswith('.mp3')]
        if files:
            audio_file = files[0]
    if not audio_file:
        return "错误：未找到音频文件，请将 mp3 文件放入 audio 文件夹", 500

    audio_url = f'/audio/{audio_file}'
    return render_template_string(HTML_TEMPLATE, audio_url=audio_url)

@app.route('/audio/<filename>')
def serve_audio(filename):
    # 安全限制：只允许 .mp3 文件
    if not filename.endswith('.mp3'):
        return "Invalid file", 403
    filepath = os.path.join(AUDIO_FOLDER, filename)
    if not os.path.exists(filepath):
        return "File not found", 404
    return send_file(filepath, mimetype='audio/mpeg')

if __name__ == '__main__':
    # 启动服务器，监听所有网络接口（方便手机访问）
    app.run(host='0.0.0.0', port=5000, debug=False)