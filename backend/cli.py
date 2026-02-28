#!/usr/bin/env python3
"""
CBOM Analyzer CLI - 命令行入口
支持通过命令行参数进行密码学代码分析

用法:
    python cli.py --yara <yara_file> --code <code_path> --lang <language> [--output <output_file>]

示例:
    python cli.py --yara signatures/crypto.yar --code ./src --lang python
    python cli.py -y rules.yar -c ./project -l c -o report.json
"""

import argparse
import json
import sys
import time
from pathlib import Path

# 添加app目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from app.core.yara_parser import YaraParser
from app.core.fuzzy_matcher import FuzzyMatcher
from app.core.cbom_generator import CBOMGenerator
from app.analyzers import get_analyzer


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="CBOM Analyzer - 密码资产清单分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s --yara crypto.yar --code ./src --lang python
  %(prog)s -y rules.yar -c ./project -l c -o report.json
  %(prog)s --yara sigs/ --code ./app --lang java --threshold 0.7

支持的语言: c, cpp, python, java, csharp, rust, perl
        """
    )
    
    parser.add_argument(
        "-y", "--yara",
        required=True,
        nargs="+",
        help="YARA特征文件路径，支持多个文件或目录（如: -y file1.yar file2.yar 或 -y dir1/ dir2/）"
    )
    
    parser.add_argument(
        "-c", "--code",
        required=True,
        help="待分析的代码路径（文件或目录）"
    )
    
    parser.add_argument(
        "-l", "--lang",
        required=True,
        choices=["c", "cpp", "c++", "python", "java", "csharp", "c#", "rust", "perl"],
        help="代码语言类型（c++/c#也可写作cpp/csharp）"
    )
    
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="输出报告文件路径（默认输出到stdout）"
    )
    
    parser.add_argument(
        "-t", "--threshold",
        type=float,
        default=0.6,
        help="模糊匹配阈值，0-1之间（默认0.6）"
    )
    
    parser.add_argument(
        "--json",
        action="store_true",
        default=True,
        help="输出JSON格式（默认）"
    )
    
    parser.add_argument(
        "--summary",
        action="store_true",
        help="仅输出摘要信息"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="显示详细日志"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="CBOM Analyzer v1.0.0"
    )
    
    return parser.parse_args()


def collect_yara_files(yara_paths: list[str]) -> list[str]:
    """收集YARA文件，支持多个文件或目录路径"""
    all_files = []
    
    for yara_path in yara_paths:
        path = Path(yara_path)
        
        if path.is_file():
            all_files.append(str(path))
        elif path.is_dir():
            files = list(path.glob("**/*.yar")) + list(path.glob("**/*.yara"))
            all_files.extend([str(f) for f in files])
        else:
            raise FileNotFoundError(f"YARA路径不存在: {yara_path}")
    
    return all_files


def run_analysis(args) -> dict:
    """执行分析"""
    start_time = time.time()
    
    # 语言别名映射（支持 c++/c# 作为参数值）
    lang_aliases = {
        "c++": "cpp",
        "c#": "csharp",
    }
    lang = lang_aliases.get(args.lang, args.lang)
    
    # 1. 收集并解析YARA文件
    yara_files = collect_yara_files(args.yara)
    if not yara_files:
        raise ValueError(f"未找到YARA文件: {args.yara}")
    
    if args.verbose:
        print(f"[INFO] 找到 {len(yara_files)} 个YARA文件", file=sys.stderr)
    
    parser = YaraParser()
    all_patterns = []
    sig_file_names = []
    
    for yara_file in yara_files:
        rules = parser.parse_file(yara_file)
        sig_file_names.append(Path(yara_file).name)
        for rule in rules:
            for sig in rule.signatures:
                if sig.pattern and not sig.pattern.startswith("hex:"):
                    all_patterns.append(sig.pattern)
    
    if not all_patterns:
        raise ValueError("YARA文件中未找到有效的函数签名")
    
    if args.verbose:
        print(f"[INFO] 提取到 {len(all_patterns)} 个函数签名", file=sys.stderr)
    
    # 2. 验证代码路径
    code_path = Path(args.code)
    if not code_path.exists():
        raise FileNotFoundError(f"代码路径不存在: {args.code}")
    
    # 3. 获取语言分析器并扫描代码
    analyzer = get_analyzer(lang)
    if args.verbose:
        print(f"[INFO] 使用 {lang} 分析器扫描代码...", file=sys.stderr)
    
    file_tokens = analyzer.scan_directory(str(code_path))
    
    if args.verbose:
        print(f"[INFO] 扫描了 {len(file_tokens)} 个文件", file=sys.stderr)
    
    # 4. 执行模糊匹配
    matcher = FuzzyMatcher(threshold=args.threshold)
    all_matches = []
    
    for file_path, tokens in file_tokens:
        try:
            rel_path = str(Path(file_path).relative_to(code_path))
        except ValueError:
            rel_path = file_path
        
        matches = matcher.match_tokens_in_file(tokens, all_patterns, rel_path)
        all_matches.extend(matches)
    
    if args.verbose:
        print(f"[INFO] 找到 {len(all_matches)} 个匹配", file=sys.stderr)
    
    # 5. 生成CBOM报告
    scan_duration = time.time() - start_time
    cbom_gen = CBOMGenerator()
    
    report = cbom_gen.generate(
        matches=all_matches,
        target_path=str(code_path),
        language=lang,
        signature_files=sig_file_names,
        total_files_scanned=len(file_tokens),
        scan_duration=scan_duration,
    )
    
    return report


def print_summary(report: dict):
    """打印摘要信息"""
    summary = report.get("summary", {})
    
    print("=" * 50)
    print("CBOM 分析报告摘要")
    print("=" * 50)
    print(f"扫描文件数: {summary.get('total_files_scanned', 0)}")
    print(f"匹配总数: {summary.get('total_matches', 0)}")
    print(f"密码组件数: {summary.get('total_components', 0)}")
    print(f"风险等级: {summary.get('risk_level', 'unknown')}")
    print(f"扫描耗时: {summary.get('scan_duration', 0):.2f}秒")
    print("=" * 50)
    
    components = report.get("components", [])
    if components:
        print("\n检测到的密码组件:")
        for comp in components[:10]:  # 最多显示10个
            print(f"  - {comp.get('name', 'unknown')} ({comp.get('match_count', 0)} 匹配)")
        if len(components) > 10:
            print(f"  ... 还有 {len(components) - 10} 个组件")


def main():
    """主函数"""
    args = parse_args()
    
    try:
        report = run_analysis(args)
        
        if args.summary:
            print_summary(report)
        else:
            output = json.dumps(report, ensure_ascii=False, indent=2)
            
            if args.output:
                Path(args.output).write_text(output, encoding="utf-8")
                print(f"[INFO] 报告已保存到: {args.output}", file=sys.stderr)
            else:
                print(output)
        
        # 返回码：有高风险返回1，否则返回0
        risk = report.get("summary", {}).get("risk_level", "low")
        sys.exit(1 if risk == "high" else 0)
        
    except FileNotFoundError as e:
        print(f"[ERROR] 文件未找到: {e}", file=sys.stderr)
        sys.exit(2)
    except ValueError as e:
        print(f"[ERROR] 参数错误: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"[ERROR] 分析失败: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
