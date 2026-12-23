import Foundation
import Vision
import CoreImage
import CoreImage.CIFilterBuiltins
import ImageIO
let input=URL(fileURLWithPath:CommandLine.arguments[1])
let output=URL(fileURLWithPath:CommandLine.arguments[2])
let img=CIImage(contentsOf:input,options:[.applyOrientationProperty:true])!
let request=VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat=kCVPixelFormatType_OneComponent8
let handler=VNImageRequestHandler(ciImage:img,options:[:])
try handler.perform([request])
let mask=CIImage(cvPixelBuffer:request.results![0].pixelBuffer)
let ctx=CIContext(options:[.workingColorSpace: NSNull()])
print("size",img.extent,mask.extent)
try ctx.writePNGRepresentation(of: mask, to:output, format:.L8, colorSpace:CGColorSpaceCreateDeviceGray())
