"""Export saved, executed notebooks with local equation rendering."""
from pathlib import Path
import argparse,re
import nbformat
from nbconvert import HTMLExporter
from traitlets.config import Config

ROOT=Path(__file__).resolve().parent
def export(source,destination):
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=False)
    if not (ROOT/'assets/tex-svg.js').is_file():raise FileNotFoundError('Local MathJax is required.')
    # HTML directories must be one level below the companion root for asset links.
    import os
    asset=Path(os.path.relpath(ROOT/'assets/tex-svg.js',destination)).as_posix()
    for path in sorted(Path(source).glob('*.ipynb')):
        nb=nbformat.read(path,as_version=4)
        for cell in nb.cells:
            if cell.cell_type=='code' and (cell.execution_count is None or any(o.output_type=='error' for o in cell.outputs)):
                raise ValueError('Execute all cells successfully before exporting.')
        config=Config();config.HTMLExporter.exclude_input=True
        html,_=HTMLExporter(config=config,template_name='lab').from_notebook_node(nb)
        mathjax=r'''<script>window.MathJax={tex:{inlineMath:[['$','$'],['\\(','\\)']],displayMath:[['$$','$$'],['\\[','\\]']],processEscapes:true},svg:{fontCache:'local'},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']}};</script>'''+f'<script defer src="{asset}"></script>'
        html=re.sub(r'<!-- Load mathjax -->.*?<!-- End of mathjax configuration -->',lambda m:mathjax,html,flags=re.S)
        html=re.sub(r'<script src="https://cdnjs.cloudflare.com/ajax/libs/require.js/[^\"]+"></script>','',html)
        html=re.sub(r'<script type="module">.*?</script>','',html,flags=re.S)
        root_link=Path(os.path.relpath(ROOT,destination)).as_posix()
        html=html.replace('href="../','href="'+root_link+'/')
        html=re.sub(r'/\*(?:(?!\*/).)*\bTODO\b(?:(?!\*/).)*\*/','',html,flags=re.S)
        css='<style>body{background:#fafbfc}.jp-Notebook{max-width:1080px;margin:auto;padding:32px 40px}.jp-RenderedHTMLCommon{font-size:16px;line-height:1.65;color:#24343d}.jp-RenderedHTMLCommon h1,.jp-RenderedHTMLCommon h2{color:#163f52}.jp-RenderedHTMLCommon table{font-size:13px}.table-scroll{overflow-x:auto;max-width:100%}img{max-width:100%;height:auto} @media(max-width:700px){.jp-Notebook{padding:14px}}</style>'
        html=html.replace('</head>',css+'</head>')
        (destination/(path.stem+'.html')).write_text(html,encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',default='notebooks');p.add_argument('--output',required=True)
    a=p.parse_args();export(a.source,a.output)
