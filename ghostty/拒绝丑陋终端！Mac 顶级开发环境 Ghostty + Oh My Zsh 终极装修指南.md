## 第一步：选对“脸面” —— Ghostty 终端
下载地址：[https://ghostty.org/download](https://ghostty.org/download)

安装后第一次打开，可以看到目前的样式和自带的终端基本一样，使用comand+, 查看当前配置为空白。

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774009945010-b0e36791-63e5-4c78-b9c0-85c95c3ae925.png)

不过放心，我已经为大家准备好了我自己使用的配置，复制保存至配置文件，然后重启Ghostty就看到效果啦。

配置文件地址：

[https://raw.githubusercontent.com/suversal/warehouse/refs/heads/main/ghostty/config](https://raw.githubusercontent.com/suversal/warehouse/refs/heads/main/ghostty/config)

效果如下，这时对比自带终端差距还是不算大，只是新增了基本样式并分配了快捷键（可以在配置文件中查询相关配置）

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774010299279-6674ba6a-46b5-40d5-9ebd-34f0fa6c6225.png)

**核心快捷键**：

+ `Cmd + Shift + ,`：快速重载配置。
+ `Ctrl + ~`：全局呼出/隐藏终端（Quake 模式）。
+ `Cmd + D` / `Cmd + Shift + D`：左右/上下分屏。

## 第二步：穿上西装 —— Oh My Zsh & Agnoster
### 2.1 仓库地址
[https://github.com/ohmyzsh/ohmyzsh](https://github.com/ohmyzsh/ohmyzsh)

打开终端（自带的或 Ghostty 都行），粘贴运行这条命令：

```bash
curl	sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774010448870-471f6f06-0918-4d5b-b963-7e2e4decfd69.png)

此时，已经初见端倪，终端目前已经有了一些基础样式

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774010653388-216297ca-0448-487b-892c-93144d98f258.png)

### 2.2 核心配置文件：`.zshrc`
注意：Oh My Zsh 的所有设置都藏在你用户家目录下的 `.zshrc` 文件里。

第一次安装后，会覆盖原有的配置，不过你放心，已经贴心的备份好了，

别担心，这是 Oh My Zsh 安装脚本的一个“常规操作”，但它其实非常贴心地为你留了后路。

在安装过程中，Oh My Zsh 会自动检测已存在的 `.zshrc`，并将其重命名备份，而不是直接永久删除。你可以通过以下步骤找回原来的配置：

1. 寻找备份文件

在终端（Ghostty 或自带终端均可）中输入以下命令：

Bash

```plain
ls -a ~ | grep .zshrc
```

你通常会看到类似以下的文件列表：

+ `.zshrc` (当前被 Oh My Zsh 覆盖后的新文件)
+ `**.zshrc.pre-oh-my-zsh**` (这就是你原来的配置备份！)

2. 找回内容

因为你现在需要 Oh My Zsh 的功能，所以最好不要直接覆盖回去。你可以打开备份文件，复制你需要的内容：

Bash

```plain
open -e ~/.zshrc.pre-oh-my-zsh
```

这会用“文本编辑”打开旧文件。你可以把里面原来的 `alias`（别名）、环境变量（如 `export PATH=...`）或 Java 相关配置复制出来，粘贴到新的 `.zshrc` 文件末尾。

配合 agnoster 箭头主题，整个终端的“高级感”直接拉满。

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774015177340-665bd2c9-eac6-40ea-b684-02ddca661138.png)

### 2.4 设置主题
我们使用比较热门的主题

在.zshrc中修改以下配置即可

```bash
ZSH_THEME="agnoster"
```

此时，已经初见端倪，终端中色彩变丰富了

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774011171167-bec4d337-c290-40b4-91ca-e8efcd2273de.png)

**关于 Ghostty 的特别提醒**

由于 Ghostty 支持很多高级特性（比如 24-bit color 和 GPU 加速），配置时注意：

+ **字体问题：** 如果你选的主题带有很多特殊图标（比如 `agnoster`），你需要安装 **Nerd Fonts**，否则会出现乱码方块。
+ **两边通用：** 你在 Ghostty 里看到的提示符样式，在自带终端里也会一模一样。

默认情况下，mac自带终端设置的字体是不支持部分图标的，所有会乱码。

在`设置 -> 描述文件 -> 文本 -> 字体` 修改字体、主题即可，效果见下图。

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774011394634-b15ecd9f-28a8-42cd-870e-7d9452e816ef.png)

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774011725401-50090e03-0b4a-4e71-a7e1-62868a78ab3b.png)

### 2.5 zshrc建议配置
1.精简用户信息，在文件的**最后一行**添加：

Bash

```plain
DEFAULT_USER=$USER
```

然后执行 `source ~/.zshrc`。这样你的终端就会变得极简且精致。

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774012262449-0e458c38-3c2d-4036-bb3a-37bdebcf9d90.png)

2.缩短路径显示（解决 agnoster 的痛点）

`agnoster` 主题有一个痛点：如果你进入一个很深的项目目录（比如 `~/Documents/work/project/src/main/java/...`），路径会占满整行，留给敲命令的地方极小。

**解决方法：** 在 `.zshrc` 的**最末尾**添加这段代码，它会将路径缩写（比如 `/Users/sue/Documents` 缩写为 `~/D`）：

Bash

```plain
# 限制路径显示层级，只显示最后两个目录
prompt_dir() {
  prompt_segment blue $CURRENT_FG '%2~'
}
```

3. 配置 Ghostty 的鼠标点击跳转

Ghostty 有个神级功能：你可以像在 IDE 里一样，按住键盘按键点击路径直接打开文件。 在 `~/.config/ghostty/config` 中确保有这一行（**默认开启**）：

Bash

```plain
# 按住 Command 点击路径或 URL 可直接打开
mouse-shift-capture = true
```

## 第三步：黑科技插件
### 3.1 自动补全、语法高亮
这是提升终端体验最明显的两个功能。依次在终端运行以下两条安装命令：

**Bash**

```plain
# zsh-autosuggestions（自动补全，基于历史记录）：
# 安装自动补全插件
git clone https://github.com/zsh-users/zsh-autosuggestions ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-autosuggestions

# zsh-syntax-highlighting（语法高亮，命令输错会变红）：
# 安装语法高亮插件（语法高亮，命令输错会变红）：
git clone https://github.com/zsh-users/zsh-syntax-highlighting.git ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-syntax-highlighting
```

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774011241759-0a4d55f1-58a4-4ec1-ab7f-d1ffb4a7073c.png)

最后一步： 在 `.zshrc` 文件里找到 `plugins=(git)` 这一行，把它改成： 

`plugins=(git zsh-autosuggestions zsh-syntax-highlighting)`

### 3.2 Oh My Zsh 自带的 `extract` 和 `z` 插件
在 `.zshrc` 的 `plugins=(...)` 里加上这两个：plugins=(git z extract)

+ `**z**`: 智能路径跳转。比如经常去 `~/Documents/work/sentinel`，下次只需输入 `z sen` 就能瞬间跳过去，不用一层层 `cd`。
+ `**extract**`: 万能解压。不管是 `.zip`、`.tar.gz` 还是 `.7z`，统一只用一个命令：`x 文件名`。

## 4 让 `ls` 再次伟大：`exa` 或 `eza`
 使用`**eza**` 代替自带的 `ls`实现带图标、带 Git 状态的极品 `ls` 效果

### 4.1 安装：
```plain
brew install eza
```

安装完成后，最精彩的部分来了，打开你的 `.zshrc`，在文件末尾添加以下别名（Alias）：

### 4.2 别名配置
```plain
# 使用 eza 代替传统的 ls，添加图标、显示 Git 状态、按目录优先排序
alias ls='eza --icons --git --group-directories-first'
alias ll='eza -lh --icons --git --group-directories-first'
alias lt='eza --tree --level=2 --icons' # 树状显示，看项目结构神器
```

保存并运行 `source ~/.zshrc`。

见证奇迹的时刻，现在，在你的目录或者任何一个 Java 项目目录下输入 ls 或 ll  
你会看到：

文件夹前面有目录图标 📂。

.java 文件前面会出现咖啡杯图标 ☕。

如果是 Git 仓库，文件权限旁边会直接显示该文件是 Modified 还是 New。<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774015321891-467aae54-55f1-4564-887a-c97fee94da40.png)



到这里我们的ghostty基本配置的差不多，不对我还要继续推荐一个神器

## 第五步：重头戏 —— Yazi 文件管理器
Yazi = 新一代“超快 + 类 GUI 体验”的终端文件管理器

### **5.1 安装**
**官网  
**[**https://yazi-rs.github.io/docs/installation#homebrew**](https://yazi-rs.github.io/docs/installation#homebrew)

```bash
brew install yazi ffmpeg-full sevenzip jq poppler fd ripgrep fzf zoxide resvg imagemagick-full font-symbols-only-nerd-font
```

安装可能会比较慢，10分钟左右。

安装之后使用 yazi命令打开，看到以下效果就代表成功了，这是你可以直接通过键盘在终端中操作大部分文件。

<!-- 这是一张图片，ocr 内容为： -->
![](https://cdn.nlark.com/yuque/0/2026/png/22566502/1774016092625-59f9495a-0ef8-47fe-9c82-48b18dddeeca.png)

### 5.2 基础操作（像打游戏一样）
在终端输入 `y` 或 `yazi` 启动。它的操作逻辑非常符合直觉：

+ **方向键 / hjkl**：
    - `←` / `h`：退回上一级目录。
    - `↓` / `j`：向下移动。
    - `↑` / `k`：向上移动。
    - `→` / `l`：进入目录或打开文件。
+ **预览**：当你停在一个文件上时，右侧窗口会自动显示内容（代码高亮、图片预览、PDF 甚至视频信息）。
+ **退出**：按 `q`。

### 5.3 进阶快捷键（提高效率）
| **按键** | **功能** |
| --- | --- |
| `**Enter**` | 打开文件（通常会调用你的默认编辑器或关联程序） |
| `**Space**` | 选中/取消选中文件（用于批量操作） |
| `**y**` | 复制文件 (Copy) |
| `**x**` | 剪切文件 (Cut) |
| `**p**` | 粘贴文件 (Paste) |
| `**d**` | 删除文件到废纸篓 |


### 5.4 让 Yazi 更好用的两个配置
#### **A. 解决“退出即失踪”**
默认情况下，你在 Yazi 里切了好半天目录，按 `q` 退出后，终端还是停留在进入前的那个位置。

**解决方法：** 在你的 `.zshrc` 末尾添加这个官方推荐的脚本：

Bash

```plain
function y() {
	local tmp="$(mktemp -t "yazi-cwd.XXXXXX")"
	yazi "$@" --cwd-file="$tmp"
	if cwd="$(cat -- "$tmp")" && [ -n "$cwd" ] && [ "$cwd" != "$PWD" ]; then
		builtin cd -- "$cwd"
	fi
	rm -f -- "$tmp"
}
```

保存并 `source ~/.zshrc`。以后你输入 `**y**` 启动，退出时终端会自动 `cd` 到你最后停留在 Yazi 里的那个目录。

#### **B. 在 Ghostty 中预览图片**
因为你用的是 Ghostty，它是原生支持 Kitty 图形协议的。Yazi 会自动识别并开启图片预览。你可以找个图片文件夹试试，那种在终端里丝滑刷图的感觉非常爽。

