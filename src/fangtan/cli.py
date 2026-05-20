"""FangTan AI CLI - Command-line interface."""
import argparse
import json
import sys

from fangtan import __version__
from fangtan.agents.investment_analyzer import InvestmentAnalyzer
from fangtan.agents.mortgage_analyzer import MortgageAnalyzer
from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.scoring.scorer import PropertyScorer


def cmd_analyze(args):
    analyzer = PropertyAnalyzer()
    result = analyzer.analyze(
        city=args.city,
        district=args.district,
        community=args.community,
        price=float(args.price),
        area=float(args.area),
        bedrooms=int(args.bedrooms),
        floor=args.floor,
        year_built=int(args.year) if args.year else None,
    )
    _print_result(result, args)


def cmd_invest(args):
    analyzer = InvestmentAnalyzer()
    result = analyzer.analyze(
        purchase_price=float(args.price),
        monthly_rent=float(args.rent),
        down_payment_pct=float(args.down_payment) / 100,
        loan_rate=float(args.rate) / 100,
        loan_years=int(args.years),
        annual_appreciation=float(args.appreciation) / 100,
    )
    _print_result(result, args)


def cmd_mortgage(args):
    calculator = MortgageAnalyzer()
    result = calculator.calculate(
        total_price=float(args.price),
        down_payment_pct=float(args.down_payment) / 100,
        loan_rate=float(args.rate) / 100,
        loan_years=int(args.years),
        loan_type=args.loan_type,
        fund_loan_amount=float(args.fund_amount) if args.fund_amount else 0,
    )
    _print_result(result, args)


def cmd_score(args):
    scorer = PropertyScorer()
    result = scorer.score(
        location_score=float(args.location),
        school_score=float(args.school) if args.school else 50,
        transport_score=float(args.transport) if args.transport else 50,
        amenity_score=float(args.amenity) if args.amenity else 50,
        condition_score=float(args.condition) if args.condition else 50,
        value_score=float(args.value) if args.value else 50,
    )
    _print_result(result, args)


def cmd_ai(args):
    """LLM-powered property advice (streams to stdout when --stream)."""
    from fangtan.llm import LLMUnavailable, build_advice_prompt, get_llm_client

    analyzer = PropertyAnalyzer()
    property_info = analyzer.analyze(
        city=args.city,
        district=args.district,
        community=args.community,
        price=float(args.price),
        area=float(args.area),
        bedrooms=int(args.bedrooms),
        floor=args.floor,
        year_built=int(args.year) if args.year else None,
    )
    prompt = build_advice_prompt(property_info, user_question=args.question)
    llm = get_llm_client()

    if not llm.enabled:
        print("⚠️  未设置 FANGTAN_OPENAI_API_KEY，回退到规则引擎建议：\n")
        print(property_info.get("AI建议", ""))
        if args.json:
            print(json.dumps(property_info, ensure_ascii=False, indent=2))
        return

    try:
        if args.stream:
            for delta in llm.stream(prompt):
                sys.stdout.write(delta)
                sys.stdout.flush()
            print()
        else:
            answer = llm.complete(prompt)
            if args.json:
                print(json.dumps({"advice": answer, "property": property_info}, ensure_ascii=False, indent=2))
            else:
                print("=" * 50)
                print(answer)
                print("=" * 50)
    except LLMUnavailable as exc:
        print(f"❌ LLM 调用失败：{exc}", file=sys.stderr)
        sys.exit(2)


def cmd_serve(args):
    """Start the FangTan AI Web API."""
    try:
        import uvicorn
    except ImportError:
        print("❌ uvicorn 未安装。请运行 `pip install fangtan-ai` 安装运行时依赖。", file=sys.stderr)
        sys.exit(2)

    uvicorn.run(
        "fangtan.api.main:app",
        host=args.host,
        port=int(args.port),
        reload=args.reload,
        log_level=args.log_level.lower(),
        workers=int(args.workers) if not args.reload else 1,
    )


def _print_result(result, args):
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if isinstance(result, dict):
            print("\n" + "=" * 50)
            for k, v in result.items():
                print(f"  {k}: {v}")
            print("=" * 50)
        else:
            print(result)


def _add_property_args(parser):
    parser.add_argument("--city", required=True, help="City (e.g., 北京, 上海)")
    parser.add_argument("--district", required=True, help="District (e.g., 朝阳, 浦东)")
    parser.add_argument("--community", default="", help="Community/小区 name")
    parser.add_argument("--price", required=True, help="Total price in 万元 (e.g., 500)")
    parser.add_argument("--area", required=True, help="Area in ㎡ (e.g., 89)")
    parser.add_argument("--bedrooms", default=2, help="Number of bedrooms")
    parser.add_argument("--floor", default="中", help="Floor level: 低/中/高")
    parser.add_argument("--year", default="", help="Year built")


def main():
    parser = argparse.ArgumentParser(
        prog="fangtan",
        description="🏠 FangTan AI - 房产智脑 · AI-powered Chinese Real Estate Analyst",
        epilog=(
            "Examples:\n"
            "  fangtan analyze --city 北京 --district 朝阳 --price 500 --area 89 --bedrooms 2\n"
            "  fangtan invest --price 500 --rent 8000 --rate 3.5 --years 30\n"
            "  fangtan mortgage --price 500 --down-payment 35 --rate 3.5 --years 30\n"
            "  fangtan score --location 80 --school 90 --transport 70\n"
            "  fangtan ai --city 北京 --district 朝阳 --price 500 --area 89 --stream\n"
            "  fangtan serve --host 0.0.0.0 --port 8000"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-v", "--version", action="version", version=f"fangtan {__version__}")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    sub = parser.add_subparsers(dest="command", help="Available commands")

    p = sub.add_parser("analyze", help="Property analysis")
    _add_property_args(p)
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("invest", help="Investment analysis")
    p.add_argument("--price", required=True, help="Purchase price in 万元")
    p.add_argument("--rent", required=True, help="Monthly rent in 元")
    p.add_argument("--down-payment", default=35, help="Down payment percentage (default: 35)")
    p.add_argument("--rate", default=3.5, help="Annual loan rate % (default: 3.5)")
    p.add_argument("--years", default=30, help="Loan years (default: 30)")
    p.add_argument("--appreciation", default=3, help="Annual appreciation % (default: 3)")
    p.set_defaults(func=cmd_invest)

    p = sub.add_parser("mortgage", help="Chinese mortgage calculator")
    p.add_argument("--price", required=True, help="Total price in 万元")
    p.add_argument("--down-payment", default=35, help="Down payment % (default: 35)")
    p.add_argument("--rate", default=3.5, help="Annual rate % (default: 3.5)")
    p.add_argument("--years", default=30, help="Loan years (default: 30)")
    p.add_argument("--loan-type", default="commercial",
                   choices=["commercial", "fund", "combined"],
                   help="Loan type: commercial(商业)/fund(公积金)/combined(组合)")
    p.add_argument("--fund-amount", default="", help="Fund loan amount in 万元 (for combined)")
    p.set_defaults(func=cmd_mortgage)

    p = sub.add_parser("score", help="Property scoring (0-100)")
    p.add_argument("--location", required=True, help="Location score (0-100)")
    p.add_argument("--school", default="", help="School district score (0-100)")
    p.add_argument("--transport", default="", help="Transportation score (0-100)")
    p.add_argument("--amenity", default="", help="Amenities score (0-100)")
    p.add_argument("--condition", default="", help="Property condition score (0-100)")
    p.add_argument("--value", default="", help="Value for money score (0-100)")
    p.set_defaults(func=cmd_score)

    # ai
    p = sub.add_parser("ai", help="LLM-powered property advice")
    _add_property_args(p)
    p.add_argument("--question", default="请给出综合的购房建议", help="Question for the LLM")
    p.add_argument("--stream", action="store_true", help="Stream the response to stdout")
    p.set_defaults(func=cmd_ai)

    # serve
    p = sub.add_parser("serve", help="Start the Web API server")
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", default=8000)
    p.add_argument("--reload", action="store_true", help="Auto-reload on code change (dev)")
    p.add_argument("--workers", default=1, help="Uvicorn workers (ignored with --reload)")
    p.add_argument("--log-level", default="info",
                   choices=["critical", "error", "warning", "info", "debug", "trace"])
    p.set_defaults(func=cmd_serve)

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
