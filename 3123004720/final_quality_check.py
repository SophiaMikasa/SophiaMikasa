#!/usr/bin/env python
"""
最终代码质量检查脚本 - Python 3.14 完全兼容版本
只使用确认兼容的工具
"""

import subprocess
import sys

# 移除这行
# from typing import Tuple

def check_tool_available(tool_name: str) -> bool:
    """检查工具是否可用"""
    try:
        subprocess.run(
            [tool_name, "--version"], capture_output=True, check=True, timeout=10
        )
        return True
    except Exception:
        return False


def run_ruff_check() -> tuple[bool, str]:
    """运行 ruff 全面检查"""
    try:
        # 运行检查
        result = subprocess.run(
            ["ruff", "check", "*.py", "--output-format=text"],
            capture_output=True,
            text=True,
            shell=True,
        )
        return result.returncode == 0, result.stdout + result.stderr
    except Exception as e:
        return False, f"Ruff 执行错误: {str(e)}"


def run_ruff_format_check() -> tuple[bool, str]:
    """检查代码格式"""
    try:
        result = subprocess.run(
            ["ruff", "format", "--check", "*.py"],
            capture_output=True,
            text=True,
            shell=True,
        )
        return result.returncode == 0, result.stdout + result.stderr
    except Exception as e:
        return False, f"Ruff format 执行错误: {str(e)}"


def run_pylint_check() -> tuple[bool, str]:
    """运行 pylint 检查（如果可用）"""
    try:
        result = subprocess.run(
            ["pylint", "*.py", "--output-format=text", "--score=yes", "--exit-zero"],
            capture_output=True,
            text=True,
            shell=True,
            timeout=60,
        )
        return True, result.stdout + result.stderr  # pylint 总是返回有用信息
    except Exception as e:
        return False, f"Pylint 执行错误: {str(e)}"


def main():
    """主函数"""
    print("=" * 80)
    print("🔍 最终代码质量检查报告 (Python 3.14 完全兼容版本)")
    print("=" * 80)

    # 检查 ruff 可用性
    if not check_tool_available("ruff"):
        print("❌ Ruff 不可用，请先安装:")
        print("   pip install ruff")
        return

    print("\n📋 工具状态:")
    print("  ✅ ruff - 主要检查工具 (兼容)")

    pylint_available = check_tool_available("pylint")
    if pylint_available:
        print("  ✅ pylint - 补充分析工具 (兼容)")
    else:
        print("  ⚠️  pylint - 不可用 (可选)")

    print("  ❌ flake8, mypy, pycodestyle - 与 Python 3.14 不兼容 (已跳过)")

    print("\n" + "=" * 80)
    print("🚀 开始检查...")
    print("=" * 80)

    results = {}

    # 1. Ruff 代码检查
    print("\n🔍 运行 RUFF 代码检查...")
    success, output = run_ruff_check()
    results["ruff_check"] = {"success": success, "output": output}

    if success:
        print("  ✅ Ruff 检查 - 通过")
    else:
        print("  ❌ Ruff 检查 - 发现问题")

    if output.strip():
        lines = output.split("\n")[:10]
        if len(output.split("\n")) > 10:
            lines.append("... (更多详情请查看报告文件)")
        print("  📄 问题预览:\n    " + "\n    ".join(lines))

    # 2. Ruff 格式检查
    print("\n🎨 运行 RUFF 格式检查...")
    success, output = run_ruff_format_check()
    results["ruff_format"] = {"success": success, "output": output}

    if success:
        print("  ✅ 代码格式 - 符合标准")
    else:
        print("  ❌ 代码格式 - 需要调整")

    if output.strip():
        lines = output.split("\n")[:5]
        print("  📄 格式问题:\n    " + "\n    ".join(lines))

    # 3. Pylint 检查（如果可用）
    if pylint_available:
        print("\n📊 运行 PYLINT 深度分析...")
        success, output = run_pylint_check()
        results["pylint"] = {"success": success, "output": output}

        print("  ✅ Pylint 分析 - 完成")

        # 提取评分
        if "Your code has been rated at" in output:
            for line in output.split("\n"):
                if "Your code has been rated at" in line:
                    print(
                        f"  📊 代码评分: {line.split('Your code has been rated at')[1].strip()}"
                    )
                    break

    # 生成总结
    print("\n" + "=" * 80)
    print("📊 检查总结")
    print("=" * 80)

    ruff_issues = not results["ruff_check"]["success"]
    format_issues = not results["ruff_format"]["success"]

    print("\n📈 检查结果:")
    print(f"  • 代码质量检查: {'❌ 有问题' if ruff_issues else '✅ 通过'}")
    print(f"  • 代码格式检查: {'❌ 需调整' if format_issues else '✅ 符合标准'}")
    if pylint_available:
        print("  • 深度代码分析: ✅ 已完成")

    if not ruff_issues and not format_issues:
        print("\n🎉 恭喜！代码质量优秀！")
        print("   ✨ 所有检查都通过了")
        print("   🚀 代码已准备好投入使用")
    else:
        print("\n🔧 需要修复的问题:")
        if ruff_issues:
            print("   • 代码质量问题 - 运行 'ruff check *.py --fix' 自动修复")
        if format_issues:
            print("   • 代码格式问题 - 运行 'ruff format *.py' 自动格式化")

    # 保存详细报告
    report_file = "final_quality_report.txt"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("最终代码质量检查详细报告\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Python 版本: {sys.version}\n")
        f.write("检查工具: ruff" + (" + pylint" if pylint_available else "") + "\n")
        f.write("不兼容工具: flake8, mypy, pycodestyle\n\n")

        for tool, result in results.items():
            f.write(f"{tool.upper().replace('_', ' ')} 结果:\n")
            f.write("-" * 30 + "\n")
            f.write(f"状态: {'✅ 通过' if result['success'] else '❌ 需要关注'}\n")
            f.write(f"详细输出:\n{result['output']}\n")
            f.write("\n" + "=" * 50 + "\n\n")

    print(f"\n📄 详细报告已保存到: {report_file}")

    # 提供下一步建议
    print("\n💡 下一步建议:")
    if ruff_issues or format_issues:
        print("  1. 🔧 修复问题:")
        if ruff_issues:
            print("     ruff check *.py --fix")
        if format_issues:
            print("     ruff format *.py")
        print("  2. 🔄 重新运行检查验证修复")
        print("  3. 📚 查看详细报告了解所有问题")
    else:
        print("  1. 🎯 代码已达到高质量标准")
        print("  2. 📦 可以考虑打包发布")
        print("  3. 📝 更新文档说明代码质量")

    print("\n🌟 关于 Python 3.14:")
    print("   由于 Python 3.14 是最新版本，许多传统工具尚未完全适配")
    print("   Ruff 作为现代工具提供了最佳的兼容性和功能")
    print("   建议在生产环境中考虑使用 Python 3.12 LTS 以获得更好的生态支持")


if __name__ == "__main__":
    main()
