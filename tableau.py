"""Build a portable Tableau text connection and two linked trend views."""
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from pathlib import Path
meta=[('cohort','string','dimension','nominal'),('year','integer','dimension','ordinal'),('j_fills','real','measure','quantitative'),('f_fills','real','measure','quantitative')]
def col(x):
    return f"<column datatype='{x[1]}' name='[{x[0]}]' role='{x[2]}' type='{x[3]}'/>"
def sheet(key,name):
    return f"""<worksheet name='{name}'><table><view>
<datasources><datasource caption='Florida' name='rx'/></datasources>
<datasource-dependencies datasource='rx'>
{''.join(map(col,meta))}
<column-instance column='[year]' derivation='None' name='[none:year:ok]' pivot='key' type='ordinal'/>
<column-instance column='[cohort]' derivation='None' name='[none:cohort:nk]' pivot='key' type='nominal'/>
<column-instance column='[{key}]' derivation='Sum' name='[sum:{key}:qk]' pivot='key' type='quantitative'/>
</datasource-dependencies><aggregation value='true'/></view>
<style/><panes><pane selection-relaxation-option='selection-relaxation-allow'><view><breakdown value='auto'/></view><mark class='Bar'/></pane></panes>
<rows>([rx].[none:cohort:nk] / [rx].[sum:{key}:qk])</rows><cols>[rx].[none:year:ok]</cols></table></worksheet>"""
xml=f"""<?xml version='1.0' encoding='utf-8'?>
<workbook original-version='10.5' source-platform='mac' version='10.5' xmlns:user='http://www.tableausoftware.com/xml/user'>
<datasources><datasource caption='Florida' inline='true' name='rx' version='10.5'>
<connection class='textscan' directory='Data' filename='market.csv' header='yes' separator=',' textqualifier='&quot;'>
<relation name='market' table='[market#csv]' type='table'/></connection>
{''.join(map(col,meta))}</datasource></datasources>
<worksheets>{sheet('j_fills','Jardiance fills')}{sheet('f_fills','Farxiga fills')}</worksheets>
<dashboards><dashboard name='Florida volume'><style/><size maxheight='760' maxwidth='1100' minheight='760' minwidth='1100'/>
<zones><zone h='100000' id='1' type-v2='layout-basic' w='100000' x='0' y='0'>
<zone h='100000' id='2' name='Jardiance fills' w='50000' x='0' y='0'/>
<zone h='100000' id='3' name='Farxiga fills' w='50000' x='50000' y='0'/>
</zone></zones></dashboard></dashboards>
<windows source-height='900'><window class='worksheet' name='Jardiance fills'/><window class='worksheet' name='Farxiga fills'/><window class='dashboard' name='Florida volume'/></windows></workbook>"""
ET.fromstring(xml)
with ZipFile('Florida.twbx','w') as z:
    z.writestr('Florida.twb',xml)
    z.write('results/market.csv','Data/market.csv')
