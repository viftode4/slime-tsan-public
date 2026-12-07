import yaml
def ops():
    doc = "a: [1, 2, {b: c}]\nd: 1.5\ne: 2020-01-01\nf: |\n  text\ng: !!binary aGVsbG8=\nh: &x [1, 2]\ni: *x\n"
    obj = yaml.load(doc, Loader=yaml.SafeLoader)
    return [lambda: yaml.load(doc, Loader=yaml.CSafeLoader), lambda: yaml.load(doc, Loader=yaml.CBaseLoader),
            lambda: yaml.load(doc, Loader=yaml.CFullLoader), lambda: yaml.dump(obj, Dumper=yaml.CSafeDumper),
            lambda: yaml.dump(obj, Dumper=yaml.CDumper, default_flow_style=True), lambda: list(yaml.load_all(doc + "---\n" + doc, Loader=yaml.CSafeLoader)),
            lambda: list(yaml.parse(doc, Loader=yaml.CSafeLoader)), lambda: yaml.dump_all([obj, obj], Dumper=yaml.CSafeDumper, allow_unicode=True),
            lambda: yaml.load("[1, 2", Loader=yaml.CSafeLoader), lambda: yaml.dump("é" * 100, Dumper=yaml.CSafeDumper, width=20)]
