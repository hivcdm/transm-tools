import os
from lxml import etree

# === Setup ===
input_root = "MIA_1300_copy"
output_root = "MIA_1300_copy_transmission_replaced"
os.makedirs(output_root, exist_ok=True)

# === Replacement block as string ===
new_tc_str = """
<transmissionCoefficients>
  <maleToFemale> <!-- divided the baseline by 2, to Experiment, Dan-NMR 04 03 2025-->
    <hvl0>0.000050</hvl0>
    <hvl1>0.000050</hvl1>
    <hvl2>0.000550</hvl2>
    <hvl3>0.000600</hvl3>
    <hvl4>0.000700</hvl4>
    <hvl5>0.001150</hvl5>
    <hvl6>0.001150</hvl6>
    <primary>0.004050</primary>
    <lateStage>0.002150</lateStage>
  </maleToFemale> 
  <femaleToMale> <!-- divided the baseline by 2, to Experiment, Dan-NMR 04 03 2025-->
    <hvl0>0.000025</hvl0>
    <hvl1>0.000025</hvl1>
    <hvl2>0.000275</hvl2>
    <hvl3>0.000300</hvl3>
    <hvl4>0.000350</hvl4>
    <hvl5>0.000575</hvl5>
    <hvl6>0.000575</hvl6>
    <primary>0.002025</primary>
    <lateStage>0.001075</lateStage>
  </femaleToMale>
  <maleToMale> <!-- divided the baseline by 2, to Experiment, Dan-NMR 04 03 2025-->
    <hvl0>0.000400</hvl0>
    <hvl1>0.000400</hvl1>
    <hvl2>0.004400</hvl2>
    <hvl3>0.004800</hvl3>
    <hvl4>0.005500</hvl4>
    <hvl5>0.009000</hvl5>
    <hvl6>0.009000</hvl6>
    <primary>0.032500</primary>
    <lateStage>0.017200</lateStage>
  </maleToMale>
</transmissionCoefficients>
"""
new_tc_element = etree.fromstring(new_tc_str)

# === Recursive Replacement ===
for root_dir, _, files in os.walk(input_root):
    for file in files:
        if not file.endswith(".xml"):
            continue

        input_path = os.path.join(root_dir, file)
        rel_path = os.path.relpath(input_path, input_root)
        output_path = os.path.join(output_root, rel_path)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        print(f"\n🔧 Processing {input_path}...")
        
        try:
            parser = etree.XMLParser(remove_blank_text=True)
            tree = etree.parse(input_path, parser)
            root = tree.getroot()

            tc_elements = root.xpath(".//transmissionCoefficients")
            if not tc_elements:
                print("  ❌ No <transmissionCoefficients> found.")
                continue

            for old_tc in tc_elements:
                parent = old_tc.getparent()
                idx = parent.index(old_tc)

                # Optional: remove comment above block
                if idx > 0 and isinstance(parent[idx - 1], etree._Comment):
                    parent.remove(parent[idx - 1])
                    idx -= 1

                parent.remove(old_tc)
                parent.insert(idx, etree.fromstring(etree.tostring(new_tc_element)))
                print("  ✅ <transmissionCoefficients> block replaced.")

            tree.write(output_path, pretty_print=True, xml_declaration=True, encoding="UTF-8")
            print(f"  💾 Saved to: {output_path}")

        except Exception as e:
            print(f"  ❌ Error processing {input_path}: {e}")

print("\n✅ All done.")
