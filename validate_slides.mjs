import {pathToFileURL} from "node:url";
import path from 'node:path';
const skill=process.env.SKILL_DIR;
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const cwd=process.cwd();
const r=await finalizePresentation({workspaceDir:cwd,candidatePath:path.join(cwd,'presentation_candidate.pptx'),finalPath:path.join(cwd,'final_output','presentation_final.pptx'),pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],explicitTotalSlideCount:13,requiredNativeChartOwnerSlides:[2],nativeChartContracts:['2:1:count-distribution'],fontPolicy:{basis:'design',families:['Inter']},verifyArtifactToolImport:true,receiptPath:path.join(cwd,'deck_validation.json')});console.log(r)



